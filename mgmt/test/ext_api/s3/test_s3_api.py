from unittest import TestCase

from ext_api.s3.s3_api import S3API


class TestS3API(TestCase):
    def test_delete(self):
        pass

    def test_save_file(self):
        with open('./demo_1.png', 'rb') as f:
            file_bytes = f.read()

        api_client = S3API()
        key = 'my/path/to/demo_1.png'
        # save
        api_client.save_file(key, file_bytes)
        # should exists
        self.assertTrue(api_client.file_exists(key))
        # delete
        api_client.delete(key)
        # should not exists
        self.assertFalse(api_client.file_exists(key))

    def test_list_dir(self):
        api_client = S3API()

        parent_path = 'path/to'
        keys = ['path/to/my/file1',
                'path/to/my/deep/file2',
                'path/to/other/file3'
                ]
        with open('./demo_1.png', 'rb') as f:
            file_bytes = f.read()
        for key in keys:
            api_client.save_file(key, file_bytes)

        dir_list = api_client.list_dir(parent_path)
        self.assertTrue(sorted(dir_list) == sorted(['my', 'other']))

        for key in keys:
            api_client.delete(key)
