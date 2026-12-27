# terraria（简体中文）

用于运行 Terraria 服务器的 Docker 镜像，提供 [TShock Server](https://github.com/Pryaxis/TShock) 与 [Vanilla Server](https://terraria.wiki.gg/wiki/Server)。vanilla 镜像支持通过 `docker attach` 交互式控制台及优雅停服。

[![Auto Build](https://github.com/100pangci/terraria/actions/workflows/main.yml/badge.svg)](https://github.com/100pangci/terraria/actions/workflows/main.yml) ![Docker Image Size (tag)](https://img.shields.io/docker/image-size/ywpc05/terraria/latest) [![Docker Pulls](https://img.shields.io/docker/pulls/ywpc05/terraria.svg)](https://hub.docker.com/r/ywpc05/terraria) [![Docker Stars](https://img.shields.io/docker/stars/ywpc05/terraria.svg)](https://hub.docker.com/r/ywpc05/terraria)

[English README](README.md)

### 用法

以下示例使用已有世界 `$HOME/terraria/config/MyWorld.wld`。将 `MyWorld.wld` 换成实际文件名，保留扩展名。首次创建世界请跳到[生成新世界](#生成新世界)，先省略 `world`。

```sh
docker run --rm -dit \
  --name=terraria \
  -v "$HOME/terraria/config:/config" \
  -e world=MyWorld.wld \
  -p 7777:7777/tcp -p 7777:7777/udp \
  ywpc05/terraria:latest
```

镜像发布在 [Docker Hub](https://hub.docker.com/r/ywpc05/terraria)

### 支持的标签及对应的 `Dockerfile` 链接
* vanilla-1.4.6.2, vanilla-latest, latest [(containers/vanilla/1.4.6.2/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/vanilla/1.4.6.2/Dockerfile)
* vanilla-1.4.5.8 [(containers/vanilla/1.4.5.8/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/vanilla/1.4.5.8/Dockerfile)
* vanilla-1.4.4.9 [(containers/vanilla/1.4.4.9/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/vanilla/1.4.4.9/Dockerfile)
* vanilla-1.4.3.6 [(containers/vanilla/1.4.3.6/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/vanilla/1.4.3.6/Dockerfile)
* vanilla-1.4.2.3 [(containers/vanilla/1.4.2.3/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/vanilla/1.4.2.3/Dockerfile)
* vanilla-1.4.1.2 [(containers/vanilla/1.4.1.2/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/vanilla/1.4.1.2/Dockerfile)
* tshock-6.2.1, tshock-latest [(containers/tshock/6.2.1/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/tshock/6.2.1/Dockerfile)
* tshock-6.1.0 [(containers/tshock/6.1.0/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/tshock/6.1.0/Dockerfile)
* tshock-6.0.0 [(containers/tshock/6.0.0/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/tshock/6.0.0/Dockerfile)
* tshock-5.2.4 [(containers/tshock/5.2.4/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/tshock/5.2.4/Dockerfile)
* tshock-5.2.3 [(containers/tshock/5.2.3/Dockerfile)](https://github.com/100pangci/terraria/blob/main/containers/tshock/5.2.3/Dockerfile)

### 快速参考
- 获取帮助：\
[TShock Discussions](https://github.com/Pryaxis/TShock/discussions) 或 [Terraria Forum](https://forums.terraria.org/index.php?forums/)

- 提交问题：\
https://github.com/100pangci/terraria/issues

- 维护者：\
[Henry Skrtich of Bearded.io](https://www.bearded.io/#footer)

- 支持的 Docker 版本：\
[我们支持最新版本](https://docs.docker.com/engine/release-notes/)

### 什么是 Terraria 服务器？
Terraria 服务器为玩家通过互联网或其他网络连接、进行 [Terraria](https://terraria.org/) 多人游戏提供了一个平台。

## 使用方法

使用 Vanilla 1.4.6 或更新版本进行跨平台联机时，请同时映射服务器端口的 TCP 和 UDP。

### 生成新世界
要让服务器无需人工干预即可运行，需要预先配置一个已生成的世界。你可以使用自己已有的世界，也可以通过 Docker 生成一个，运行以下命令：
```
sudo docker run --rm -it -p 7777:7777/tcp -p 7777:7777/udp \
    -v "$HOME/terraria/config:/config" \
    --name=terraria \
    ywpc05/terraria:latest
```
然后按照提示创建新世界。

### 使用已有世界启动服务器
Vanilla 和 TShock 都会检查 `/config/$world`。例如，设置 `world=MyWorld.wld` 时，容器中必须已有 `/config/MyWorld.wld`。文件不存在时，容器会输出 `World file does not exist! Quitting...` 并退出。检查目录挂载和文件名大小写，避免在 `world` 的值里重复写入 `/config/`。

Vanilla 会在首次启动时补齐缺失的 `serverconfig.txt` 和 `banlist.txt`。让挂载目录可写，备份时一并保存整个目录。

使用已有世界启动服务器，运行以下命令：
```
sudo docker run --rm -dit \
  --name=terraria \
  -v "$HOME/terraria/config:/config" \
  -e world=MyWorld.wld \
  -p 7777:7777/tcp -p 7777:7777/udp \
  ywpc05/terraria:latest
```

如果容器名称已被占用，先用 `sudo docker ps -a --filter name=terraria` 核对状态。若原服务器仍在运行，直接连接它的控制台。要另开服务器，请使用不同的容器名、主机端口和数据目录。

### 交互式控制台（vanilla）
vanilla 镜像会将容器的 stdin 转发到服务器控制台，因此你可以附加到运行中的容器并直接输入指令：
```
sudo docker attach terraria
```
控制台指令如 `save`、`say <message>`、`kick <player>` 和 `exit` 都会立即生效。按 `Ctrl-p Ctrl-q` 断开，服务器继续运行。

停止容器时（`docker stop` 或 `docker compose down`），入口脚本会先向服务器发送 `exit`，请求保存并退出。请预留足够的停止时间，大型世界可按需增加 Compose 的 `stop_grace_period`。

### Docker Compose 示例
以下 docker-compose 文件示例可用于启动 vanilla 服务器：
```
services:
  terraria:
    image: ywpc05/terraria:latest
    ports:
      - '7777:7777/tcp'
      - '7777:7777/udp'
    restart: unless-stopped
    environment:
      - world=MyWorld.wld
    volumes:
      - "${HOME}/terraria/config:/config"
    tty: true
    stdin_open: true
```

### ywpc05/terraria:tshock-latest
TShock 是 Terraria 的服务器增强插件，使用 C# 编写，基于 Terraria Server API。它通过 JSON 管理配置，并提供了原版服务器不具备的多种功能。

TShock 和 Vanilla 支持的 Terraria 游戏版本可能不同，请查阅 [TShock 发布说明](https://github.com/Pryaxis/TShock/releases) 确认兼容性。

### ywpc05/terraria:vanilla-latest
Vanilla 是 Terraria 官方提供的服务器程序，每天自动检查官方服务端版本，发现新版本后构建镜像，并保留较旧的发行系列。

如果缺少新版本镜像，请[提交 Issue](https://github.com/100pangci/terraria/issues)。

### 常见问题
- 我能否管理 tshock 自己的插件？\
可以。如果要管理 tshock 容器的插件，请在 docker 命令中挂载 `-v <path to plugins folder>:/tshock/ServerPlugins`。如果要保留 tshock 自带的插件，需要把它们复制到 ServerPlugins 目录中，挂载会覆盖容器自带的插件。
- 我启动了容器，但它一直让我选择世界，怎么解决？\
你需要先用已有世界启动服务器（这样服务器会自动加载），或者用 `-it` 参数交互式运行容器来创建新世界。
- 服务器加载世界时返回 "System.NullReferenceException" 异常。怎么办？\
服务器需要 tty 连接。使用 `docker run` 启动时请加上 `-it` 参数；使用 docker-compose 时请添加 `tty: true`（参见此 [issue](https://github.com/beardedio/terraria/issues/7)）。

#### 备注
* 请参阅 [TShock 说明](https://ikebukuro.tshock.co/) 了解如何正确配置 Terraria 服务器。
* 其他[命令行参数](https://ikebukuro.tshock.co/#/command-line-parameters)可以附加到上述任意启动方式末尾。Docker 会将主机上的 $HOME/terraria/config 目录映射到容器内的 /config 目录。
* 运行服务器的更多信息请参考 [wiki](https://terraria.wiki.gg/wiki/Server)。

#### 许可证

The MIT License (MIT)
Copyright (c) 2026 Henry Skrtich
