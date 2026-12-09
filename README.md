# lotus-plugins

[LotusBridge](https://github.com/dingdaoyi/LotusBridge) 边缘网关的「插件中心」。网关在 **插件 → 插件中心** 里读取本仓库的 [`index.json`](index.json)，一键下载并安装。

## 目录

```
index.json            插件索引（网关只读这个文件 + entry 指向的脚本）
protocols/            南向协议插件（.py / .sh，JSON-lines 子进程协议）
sinks/                转发应用插件
```

## 索引格式

```json
{
  "plugins": [
    {
      "name": "random-demo",          // 唯一标识：字母数字 - _
      "kind": "protocol",             // protocol（南向）| sink（转发）
      "version": "1.0.0",
      "label": "随机数（示例）",
      "description": "一句话说明",
      "entry": "protocols/random_value.py"   // 相对本仓库的脚本路径
    }
  ]
}
```

## 写一个插件

脚本在网关里以子进程运行（`python3 plugins/<name>.py`），通过 stdin/stdout 的 JSON-lines 通信。继承网关自带的 `lotus_plugin.Plugin` 并实现 `read()` / `write()` / `subscribe()`，模板：

```python
#!/usr/bin/env python3
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..")]
from lotus_plugin import Plugin, run  # noqa: E402

class Mine(Plugin):
    label = "我的协议"
    version = "0.1.0"
    # 设备配置 / 点位解码的 JSON Schema，决定网关表单长什么样
    device_schema = {"type": "object", "properties": {"host": {"type": "string", "title": "地址"}}}
    decode_schema = {"type": "object", "properties": {}}

    async def open(self, device): ...
    async def read(self, points): return {p["id"]: 1.23 for p in points}

if __name__ == "__main__":
    run(Mine())
```

打日志用 `self.log("...")`（写到 stderr，网关日志里带插件名，页面上该插件卡片的「日志」弹窗能实时看到；`print()` 到 stdout 的内容会被当作协议回复丢弃，不要用）。

协议细节见网关仓库 `plugins/lotus_plugin.py`。提交 PR 前先在本地网关「插件 → 手动导入」上传脚本跑通。
