import os

from file_group.file_group_utils import init_on_new_doc
from file_store.abs_file_store import FileStore


def get_file_(file_path):
    with open(file_path, 'rb') as file_object:
        file_bytes = file_object.read()
    base_name = os.path.basename(file_path)
    return base_name, file_bytes


def file_group_for_test(file_path, file_store: FileStore):
    """
    根据一个 图片/pdf 创建一个 file group
    :param file_path 资源文件, 可以指向 test/res/下的资源
    :param file_store 默认 LocalFileStore
    """
    base_name, file_bytes = get_file_(file_path)
    file_group = init_on_new_doc(base_name, file_bytes, file_store)

    return file_group
