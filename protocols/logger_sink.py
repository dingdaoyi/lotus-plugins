#!/usr/bin/env python3
"""转发插件示例：把收到的每条采集批次 / 告警追加写到脚本同目录的 logger-sink.log，一行一个 JSON。

安装后到「向北应用 → 新增 → 已安装的转发插件」选用，绑定采集组，每轮采集写一行。
"""
import json
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..")]
from lotus_plugin import Plugin, run  # noqa: E402


class Logger(Plugin):
    label = "日志输出（转发示例）"
    kind = "sink"
    version = "1.0.0"
    # 应用里的「插件参数」表单按这个 schema 渲染；填好的值通过 open(device) 传进来
    device_schema = {
        "type": "object",
        "properties": {
            "file": {"type": "string", "title": "日志文件名", "default": "logger-sink.log", "description": "相对脚本所在目录"},
            "pretty": {"type": "boolean", "title": "格式化输出", "default": False},
        },
    }
    doc = {
        "title": "日志输出（转发示例）",
        "bodyMd": "把每条采集批次 / 告警追加写到脚本同目录的 `logger-sink.log`（一行一个 JSON），同时打到网关日志。用于走通 安装 → 新建转发应用 → 绑定采集组 → 看输出 全流程。",
    }

    def open(self, device):
        self.path = os.path.join(here, device.get("file") or "logger-sink.log")
        self.pretty = bool(device.get("pretty"))

    def on_send(self, event):
        line = json.dumps(event, ensure_ascii=False, default=str, indent=2 if self.pretty else None)
        print(line, file=sys.stderr, flush=True)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(line + "\n")


if __name__ == "__main__":
    run(Logger)
