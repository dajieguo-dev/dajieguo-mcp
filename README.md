# Dajieguo MCP · 大结果社区工具服务

每个服务独立放在 `servers/<名称>/`。首个示例 [text-stats](servers/text-stats/server.py) 只统计传入文本的 Unicode 码点数、UTF-8 字节数和行数。无需密钥、第三方依赖或网络，不打开用户文件。空串为零行，结尾换行不另加一行。

## 本地验证

在仓库根目录使用 Python 3.9 或更新版本。

```sh
python3 -B servers/text-stats/test_server.py
python3 -c 'import sys, pathlib; print(sys.executable); print(pathlib.Path("servers/text-stats/server.py").resolve())'
```

## 接入大结果

1. 阅读脚本，在设置 → MCP → 添加服务中选择本机程序。名称可填 `text-stats`。
2. 命令填上面打印的 Python 可执行文件路径。参数分两项填写，第一项为 `-I`，第二项为脚本绝对路径。不需要环境变量。
3. 仅向测试项目开放，核对命令后确认并启用服务和 MCP 总开关。保持每次询问。工具清单应出现 `text_stats`。
4. 在完整工具模式的主会话中试用。参数 `{"text":"甲\nA"}` 应得到 `{"code_points":3,"utf8_bytes":5,"lines":2}`。通过真实模型发起可能产生费用。本地测试直接使用 stdio。
5. 在设置中停用或移除服务。脚本内容更新后重新审查，不能仅凭相同的启动路径判断可信。

本机服务以当前用户身份运行，位于命令沙箱外。新增服务时说明所有文件、网络、凭据和写操作，提供离线测试及停用方法。标准输出只发协议消息，不记录用户输入或密钥，不代替用户确认。

[MIT License](LICENSE)
