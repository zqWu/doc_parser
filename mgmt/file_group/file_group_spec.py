class FileGroupSpec:
    """
    FileGroup. 一个文档所有信息, 都存储在一个 FileGroup中. 不允许跨 fg 操作文件
    规范如下:
        meta.json    # 对应
        <source_file_name>          # 源文件, 不能与同目录下的文件同名
        pages/
            cache_layout_info.json  # 全局 layout汇总, cache, 修改则失效
            1/
                page.png            # 页面图像文件
                layout_info.json    # layout 信息, 包括 bbox 和 label
                page_layout.png     # 页面图像文件 + bbox
                page_info.json      # 对应 PageInfo, 最新版本
                page_info_init.json # 初始 PageInfo, 不可修改
            2/
                page.png
                layout_info.json
                page_layout.png
                page_info.json
                page_info_init.json
        semantic_block.json     # 参考 task_semantic_block
        task.log                # 日志, 包含日志分隔符, 和日志行
        doc_parse.md            # 整篇文档生成的 markdown 文件
        chunk.json              # 对外 chunks 输出, 目前 chunks的格式未定
    """
    path_meta = 'meta.json'
    # pages 文件夹
    path_pages = 'pages'
    path_page_info_cache = 'cache_layout_info.json'
    path_page_img = 'page.png'
    path_page_img_layout = 'page_layout.png'
    path_page_info = 'page_info.json'
    path_page_info_init = 'page_info_init.json'
    # log
    path_task_log = 'task.log'
    task_log_delimiter = '$$__log_begin__$$'
    # semantic_block
    path_semantic_block = 'semantic_block.json'
    #
    path_markdown = 'doc_parse.md'
    path_chunk = 'chunk.json'
    path_outline = 'outline.json'

    @staticmethod
    def get_page_info_rel_path(page_num: int) -> str:
        """pages/{page_num}/page_info.json"""
        return f'{FileGroupSpec.path_pages}/{page_num}/{FileGroupSpec.path_page_info}'

    @staticmethod
    def get_page_info_cache_rel_path() -> str:
        """pages/cache_page_info.json"""
        return f'{FileGroupSpec.path_pages}/{FileGroupSpec.path_page_info_cache}'

    @staticmethod
    def get_page_info_init_rel_path(page_num: int) -> str:
        """pages/{page_num}/page_info_init.json"""
        return f'{FileGroupSpec.path_pages}/{page_num}/{FileGroupSpec.path_page_info_init}'

    @staticmethod
    def get_page_image_rel_path(page_num: int) -> str:
        """pages/{page_num}/page.png"""
        return f'{FileGroupSpec.path_pages}/{page_num}/{FileGroupSpec.path_page_img}'

    @staticmethod
    def get_page_element_image_rel_path(page_num, element_id):
        """pages/{page_num}/{element_id}.png"""
        return f'{FileGroupSpec.path_pages}/{page_num}/{element_id}.png'

    @staticmethod
    def get_page_image_layout_rel_path(page_num: int) -> str:
        """pages/{page_num}/page_layout.png"""
        return f'{FileGroupSpec.path_pages}/{page_num}/{FileGroupSpec.path_page_img_layout}'
