# S3 Bucket Configuration for Wedding Card Generator

## Issue Fixed
Removed `ACL='public-read'` from the upload code since modern S3 buckets have ACLs disabled by default.

## Required S3 Bucket Configuration

### 1. Block Public Access Settings
In your S3 bucket settings, configure Block Public Access:
- ✅ Block public access to buckets and objects granted through new access control lists (ACLs)
- ✅ Block public access to buckets and objects granted through any access control lists (ACLs)
- ❌ Block public access to buckets and objects granted through new public bucket or access point policies (UNCHECK)
- ❌ Block all public access (UNCHECK)

### 2. Bucket Policy
Add this bucket policy to allow public read access to uploaded files:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::YOUR-BUCKET-NAME/*"
        }
    ]
}
```

**Replace `YOUR-BUCKET-NAME` with your actual bucket name.**

### 3. CORS Configuration
Add this CORS configuration to allow uploads from your frontend:

```json
[
    {
        "AllowedHeaders": [
            "*"
        ],
        "AllowedMethods": [
            "GET",
            "PUT",
            "POST",
            "DELETE",
            "HEAD"
        ],
        "AllowedOrigins": [
            "*"
        ],
        "ExposeHeaders": [
            "ETag"
        ],
        "MaxAgeSeconds": 3000
    }
]
```

For production, replace `"*"` in AllowedOrigins with your actual domain:
```json
"AllowedOrigins": [
    "https://yourdomain.com",
    "http://localhost:3000"
]
```

## How to Apply These Settings

### Via AWS Console:
1. Go to AWS S3 Console
2. Select your bucket
3. Go to **Permissions** tab
4. Under **Block public access**, click Edit and configure as above
5. Under **Bucket policy**, click Edit and paste the policy
6. Under **Cross-origin resource sharing (CORS)**, click Edit and paste the CORS config

### Via AWS CLI:
```bash
# Update bucket policy
aws s3api put-bucket-policy --bucket YOUR-BUCKET-NAME --policy file://bucket-policy.json

# Update CORS configuration
aws s3api put-bucket-cors --bucket YOUR-BUCKET-NAME --cors-configuration file://cors-config.json
```

## Testing
After applying these settings, restart your backend server and try uploading an image again:

```bash
cd backend
python start.py
```

The upload should now work without the ACL error.

## Security Notes
- The bucket policy allows public READ access only
- Write access is still restricted to your AWS credentials
- For production, consider using CloudFront CDN in front of S3
- Consider adding bucket versioning for backup
- Enable server-side encryption for uploaded files

## Alternative: Use Pre-signed URLs (More Secure)
If you want more control, you can use pre-signed URLs instead of public bucket policy:

```python
# In storage_service.py, add this method:
def generate_presigned_url(self, key: str, expiration: int = 3600) -> str:
    """Generate a pre-signed URL for accessing an S3 object"""
    try:
        url = self.s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': self.bucket_name, 'Key': key},
            ExpiresIn=expiration
        )
        return url
    except ClientError as e:
        raise Exception(f"Failed to generate pre-signed URL: {str(e)}")
```

This approach keeps the bucket private and generates temporary URLs for each file.
