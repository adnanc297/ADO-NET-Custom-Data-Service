"""Train a CIFAR-10 CNN with augmentation, early stopping and evaluation."""
import argparse, copy, json, os
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt

CLASSES = ["airplane","automobile","bird","cat","deer","dog","frog","horse","ship","truck"]

class CNN(nn.Module):
    def __init__(self, num_classes=10):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3,32,3,padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32,64,3,padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(64,128,3,padding=1), nn.BatchNorm2d(128), nn.ReLU(), nn.MaxPool2d(2))
        self.classifier = nn.Sequential(nn.Flatten(), nn.Linear(128*4*4,256), nn.ReLU(),
                                        nn.Dropout(0.5), nn.Linear(256,num_classes))
    def forward(self,x): return self.classifier(self.features(x))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--epochs",type=int,default=20); p.add_argument("--patience",type=int,default=4)
    p.add_argument("--batch-size",type=int,default=128); p.add_argument("--data-dir",default="./data")
    p.add_argument("--output-dir",default="./artifacts"); args=p.parse_args()
    os.makedirs(args.output_dir,exist_ok=True)
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
    mean,std=(0.4914,0.4822,0.4465),(0.247,0.243,0.261)
    train_tf=transforms.Compose([transforms.RandomCrop(32,padding=4),transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(12),transforms.ToTensor(),transforms.Normalize(mean,std)])
    test_tf=transforms.Compose([transforms.ToTensor(),transforms.Normalize(mean,std)])
    base=datasets.CIFAR10(args.data_dir,train=True,download=True,transform=train_tf)
    train_set,val_set=random_split(base,[45000,5000],generator=torch.Generator().manual_seed(42))
    # Validation must not use random augmentation.
    val_base=datasets.CIFAR10(args.data_dir,train=True,download=True,transform=test_tf)
    val_set.dataset=val_base
    test_set=datasets.CIFAR10(args.data_dir,train=False,download=True,transform=test_tf)
    train_loader=DataLoader(train_set,batch_size=args.batch_size,shuffle=True,num_workers=2)
    val_loader=DataLoader(val_set,batch_size=args.batch_size,num_workers=2)
    test_loader=DataLoader(test_set,batch_size=args.batch_size,num_workers=2)
    model=CNN().to(device); criterion=nn.CrossEntropyLoss()
    optimizer=torch.optim.AdamW(model.parameters(),lr=0.001,weight_decay=1e-4)
    best_loss=float("inf"); best_weights=copy.deepcopy(model.state_dict()); stale=0; history=[]
    for epoch in range(args.epochs):
        model.train(); running=0
        for x,y in train_loader:
            x,y=x.to(device),y.to(device); optimizer.zero_grad()
            loss=criterion(model(x),y); loss.backward(); optimizer.step(); running+=loss.item()*x.size(0)
        model.eval(); val_loss=0; correct=total=0
        with torch.no_grad():
            for x,y in val_loader:
                x,y=x.to(device),y.to(device); out=model(x); val_loss+=criterion(out,y).item()*x.size(0)
                correct+=(out.argmax(1)==y).sum().item(); total+=y.size(0)
        train_loss=running/len(train_set); val_loss/=len(val_set); val_acc=correct/total
        history.append({"epoch":epoch+1,"train_loss":train_loss,"val_loss":val_loss,"val_accuracy":val_acc})
        print(f"Epoch {epoch+1}/{args.epochs} train_loss={train_loss:.4f} val_loss={val_loss:.4f} val_acc={val_acc:.4f}",flush=True)
        if val_loss<best_loss:
            best_loss=val_loss; best_weights=copy.deepcopy(model.state_dict()); stale=0
        else:
            stale+=1
            if stale>=args.patience: print("Early stopping: validation loss did not improve."); break
    model.load_state_dict(best_weights); torch.save(model.state_dict(),os.path.join(args.output_dir,"cnn_cifar10.pth"))
    y_true=[]; y_pred=[]; model.eval()
    with torch.no_grad():
        for x,y in test_loader:
            pred=model(x.to(device)).argmax(1).cpu().numpy()
            y_pred.extend(pred.tolist()); y_true.extend(y.numpy().tolist())
    report=classification_report(y_true,y_pred,target_names=CLASSES,output_dict=True,zero_division=0)
    matrix=confusion_matrix(y_true,y_pred).tolist()
    with open(os.path.join(args.output_dir,"classification_report.json"),"w") as f: json.dump(report,f,indent=2)
    with open(os.path.join(args.output_dir,"confusion_matrix.json"),"w") as f: json.dump({"classes":CLASSES,"matrix":matrix},f,indent=2)
    with open(os.path.join(args.output_dir,"training_history.json"),"w") as f: json.dump(history,f,indent=2)
    plt.figure(figsize=(9,7)); plt.imshow(matrix,cmap="Blues"); plt.title("CIFAR-10 Confusion Matrix")
    plt.xlabel("Predicted"); plt.ylabel("Actual"); plt.xticks(range(10),CLASSES,rotation=45); plt.yticks(range(10),CLASSES)
    plt.colorbar(); plt.tight_layout(); plt.savefig(os.path.join(args.output_dir,"confusion_matrix.png")); plt.close()
    print("Test accuracy:",report["accuracy"]); print("Artifacts saved to",args.output_dir)
if __name__=="__main__": main()
