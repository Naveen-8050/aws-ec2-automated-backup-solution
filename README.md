# AWS EC2 Instance Automated Backup (Serverless)

This project automates EBS snapshot creation for EC2 instances using **AWS Lambda** and **EventBridge (CloudWatch Schedule)**.

---

## 🧠 How it Works
1. The Lambda runs daily (or at any custom interval).
2. It finds all EC2 instances tagged with `Backup=true`.
3. It creates EBS snapshots for each attached volume.
4. It deletes snapshots older than 7 days (configurable).

---

## ⚙️ Deployment Steps

### Option 1: Deploy via CloudFormation
```bash
aws cloudformation deploy \
  --template-file cloudformation.yaml \
  --stack-name ec2-auto-backup \
  --capabilities CAPABILITY_IAM
