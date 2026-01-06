import os.path
from io import BytesIO
from pathlib import Path

import boto3


class S3API:
    """ minio / obs 都可以使用这个 """
    access_key = 'xxx'
    secret_key = 'xxx'
    region_name = 'https://xxx.com'
    bucket_name = 'fastagi-web'
    folder_name = 'document_ai'
    return_url_prefix = f'https://{bucket_name}.obs.cn-southwest-2.myhuaweicloud.com'


    def __init__(self):
        self.s3_client = boto3.client('s3',
                                      endpoint_url=self.region_name,
                                      aws_access_key_id=self.access_key,
                                      aws_secret_access_key=self.secret_key)

    def save_file(self, object_key, file_bytes):
        mem_file = BytesIO(file_bytes)
        self.s3_client.upload_fileobj(mem_file, self.bucket_name, object_key)
        public_url = f'{self.return_url_prefix}/{object_key}'
        return public_url

    def file_exists(self, object_key) -> bool:
        response = self.s3_client.list_objects_v2(Bucket=self.bucket_name, Prefix=object_key)
        if 'Contents' not in response:
            return False
        keys = [obj['Key'] for obj in response['Contents']]
        return object_key in keys

    def dir_exists(self, object_key) -> bool:
        """ s3 没有文件夹概念, 所有文件夹都存在 """
        return True

    def list_dir(self, object_key):
        response = self.s3_client.list_objects_v2(Bucket=self.bucket_name, Prefix=object_key)
        if 'Contents' not in response:
            return []
        keys = [obj['Key'] for obj in response['Contents']]
        # 假设 object_key = path/to
        # keys = [ path/to/my/file1, path/to/my/deep/file2, path/to/other/file3]
        # 则 dir = [ my, other ]
        key_path = Path(object_key)
        dir_set = set()
        for object_key in keys:
            dirname = os.path.dirname(object_key)
            rel_dir = str(Path(dirname).relative_to(key_path))
            rel_dir = rel_dir.split('/')[0]
            dir_set.add(rel_dir)
        return list(dir_set)

    def delete(self, object_key):
        self.s3_client.delete_object(Bucket=self.bucket_name, Key=object_key)

    def delete_prefix(self, object_key):
        response = self.s3_client.list_objects_v2(Bucket=self.bucket_name, Prefix=object_key)
        if 'Contents' not in response:
            return
        keys = [obj['Key'] for obj in response['Contents']]
        for object_key in keys:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=object_key)

    def read_file(self, object_key):
        response = self.s3_client.get_object(Bucket=self.bucket_name, Key=object_key)
        if response['Body'] is not None:
            return response['Body'].read()

    def append_bytes(self, object_key, file_bytes):
        if self.file_exists(object_key):
            # 获取原始文件内容
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=object_key)
            orig_bytes = response['Body'].read()
            modified_bytes = orig_bytes + file_bytes
            self.save_file(object_key, modified_bytes)
        else:
            # 文件不存在, 则直接写
            self.save_file(object_key, file_bytes)
