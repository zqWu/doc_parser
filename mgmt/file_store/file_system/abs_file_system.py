class FileSystemAPI:

    def fsapi_root_path(self):
        raise 'TODO'

    def fsapi_url_of(self, doc_root_rel_path):
        raise 'TODO'

    def join_two_path(self, rel_path1, rel_path2):
        raise 'TODO'

    def fsapi_exists(self, rel_path):
        raise 'TODO'

    def fsapi_exists_dir(self, rel_path):
        pass

    def fsapi_isdir(self, rel_path):
        raise 'TODO'

    def fsapi_isfile(self, rel_path):
        raise 'TODO'

    def fsapi_mkdirs(self, rel_path):
        raise 'TODO'

    def fsapi_listdir(self, rel_path):
        raise 'TODO'

    def fsapi_list_root_dir(self):
        raise 'TODO'

    def fsapi_dirname(self, rel_path):
        raise 'TODO'

    def fsapi_remove(self, rel_path):
        raise 'TODO'

    def fsapi_removetree(self, rel_path):
        raise 'TODO'

    def fsapi_writefile(self, rel_path, file_bytes) -> str:
        """返回文件 url"""
        raise 'TODO'

    def fsapi_readfile(self, rel_path):
        raise 'TODO'

    def fsapi_append(self, rel_path, file_bytes):
        raise 'TODO'

    def fsapi_persist(self, doc_id):
        raise 'TODO'
