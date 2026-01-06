import os
import sys

from common.utils import join_two_path
from file_store.abs_file_store import FileStore
from file_store.common_file_store import CommonFileStore
from file_store.file_system.local_file_system import LocalFileSystem
from file_store.file_system.memory_file_system import MemoryFileSystem
from file_store.file_system.s3_file_system import S3FileSystem

sys.path.append(os.path.dirname(os.path.realpath(__file__)))


def default_file_store() -> FileStore:
    # return memory_file_store()
    # return s3_file_store()
    return local_file_store()


def local_file_store() -> FileStore:
    curr_dir = os.path.dirname(__file__)
    output_dir = join_two_path(curr_dir, 'output')
    return CommonFileStore(LocalFileSystem(output_dir))


def s3_file_store() -> FileStore:
    return CommonFileStore(S3FileSystem())


def memory_file_store() -> FileStore:
    curr_dir = os.path.dirname(__file__)
    persist_dir = join_two_path(curr_dir, 'output')
    return CommonFileStore(MemoryFileSystem(persist_dir))
