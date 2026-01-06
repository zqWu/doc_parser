# 项目介绍
- 从 图片、pdf中, 提取信息, 并使用文本表示
- 参考 doc/DocumentAI_概要.pptx


# 整体架构 TODO


# 子项目
- mgmt:          (有状态)
    - pdf转图片
    - 根据图片自动生成信息
    - 提供人工调整功能
    - 信息保存
- layout: 布局检测、识别  (无状态)
- table: 表格识别、检测   (无状态)
- ocr: 文本检测、识别     (无状态)
- formula: 公式检测、识别 (无状态)
- figure: 图表检测、识别  (无状态)


![](./doc/arch.png)

# 项目规范

- 子模块通讯 http
- 使用 pip 做包管理
- http_server 提供http接口
    - /ruok 用于检测服务是否存活
    - 使用队列 防止性能问题

- 模块部署使用 docker

- 子项目结构规范
```
├── xxx                 xxx package
├── test                test 文件夹
├── requirements.txt    conda相关依赖
├── models/             模型文件
├── http_server/        提供http接口
├── build_image.sh      构建 docker镜像
├── startup.sh          启动脚本
└── Dockerfile
```


# 端口分配
- figure   22009
- formula  22007
- table    22010
- ocr      22008
- layout   22002
- mgmt     22006


# Git操作要求
- 每个人每次提交 只允许提交一个项目文件
    - 错误: 同时提交 ocr/xxx 和 table/yyy
    - 错误: 同时提交 README.md 和 table/zzz

# Git提交规范

```
<type>: <subject描述>
```

type表示提交类型，值有以下几种：

+ feat - 新功能 feature
+ fix - 修复 bug
+ doc - 文档注释
+ style - 代码格式(不影响代码运行的变动)
+ refactor - 重构、优化(既不增加新功能，也不是修复bug)
+ perf - 性能优化
+ test - 增加测试
+ chore - 构建过程或辅助工具的变动
+ revert - 回退
+ build - 打包

# 在 172.16.200.10 这台机器上进行 git 相关操作 (看完再动手)

- !!重要 因为这台机器上多人使用 git
    - 不允许 git config --global user.name | user.email
        - git config user.name my_name
        - git config user.email my_email
    - 不允许使用 ssh方式进行 clone


- clone, 把name/pass换成自己的git 用户名密码
```https://<name>:<pass>@gitlab.deepexi.com/fastagi/doc_parser.git```

- 如果无法进行  git clone, git pull, git push
    - 可能是 公网ip变化导致被 公司git服务器拦截
    - 检测 公网 ip地址, 命令 `curl cip.cc`. 默认地址=121.14.8.1
    - 如果ip地址不是上面默认地址, 钉钉上 与 洪强或罗鹏 说下: 172.16.200.10 这台机器无法执行git操作, 现在公网ip是 xxx
