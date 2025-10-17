
---

## 🧠 `lambda_function/lambda_backup.py`
```python
import boto3
import os
from datetime import datetime, timedelta

ec2 = boto3.client('ec2')
RETENTION_DAYS = int(os.getenv('RETENTION_DAYS', '7'))
TAG_KEY = os.getenv('BACKUP_TAG_KEY', 'Backup')
TAG_VALUE = os.getenv('BACKUP_TAG_VALUE', 'true')

def lambda_handler(event, context):
    print("Starting EC2 automated backup...")

    instances = ec2.describe_instances(
        Filters=[{'Name': f'tag:{TAG_KEY}', 'Values': [TAG_VALUE]}]
    )

    for res in instances['Reservations']:
        for inst in res['Instances']:
            instance_id = inst['InstanceId']
            for mapping in inst.get('BlockDeviceMappings', []):
                vol_id = mapping['Ebs']['VolumeId']
                print(f"Creating snapshot for {instance_id} volume {vol_id}")
                ec2.create_snapshot(
                    VolumeId=vol_id,
                    Description=f"Backup {instance_id} {datetime.utcnow().isoformat()}",
                    TagSpecifications=[{
                        'ResourceType': 'snapshot',
                        'Tags': [
                            {'Key': 'InstanceId', 'Value': instance_id},
                            {'Key': 'CreatedBy', 'Value': 'LambdaBackup'},
                            {'Key': 'BackupDate', 'Value': datetime.utcnow().strftime('%Y-%m-%d')}
                        ]
                    }]
                )

    cleanup_old_snapshots()
    print("✅ Backup completed successfully.")

def cleanup_old_snapshots():
    cutoff = datetime.utcnow() - timedelta(days=RETENTION_DAYS)
    snapshots = ec2.describe_snapshots(
        Filters=[{'Name': 'tag:CreatedBy', 'Values': ['LambdaBackup']}]
    )['Snapshots']

    for snap in snapshots:
        if snap['StartTime'].replace(tzinfo=None) < cutoff:
            print(f"Deleting old snapshot {snap['SnapshotId']}")
            ec2.delete_snapshot(SnapshotId=snap['SnapshotId'])
