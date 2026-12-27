# terraria

Docker images to run a Terraria Server. Images with [TShock Server](https://github.com/Pryaxis/TShock) or [Vanilla Server](https://terraria.wiki.gg/wiki/Server) are available. The vanilla image supports an interactive console via `docker attach` and graceful shutdown.


[![Auto Build](https://github.com/100pangci/terraria/actions/workflows/main.yml/badge.svg)](https://github.com/100pangci/terraria/actions/workflows/main.yml) ![Docker Image Size (tag)](https://img.shields.io/docker/image-size/ywpc05/terraria/latest) [![Docker Pulls](https://img.shields.io/docker/pulls/ywpc05/terraria.svg)](https://hub.docker.com/r/ywpc05/terraria) [![Docker Stars](https://img.shields.io/docker/stars/ywpc05/terraria.svg)](https://hub.docker.com/r/ywpc05/terraria)

**简体中文**: [README_zh-CN.md](README_zh-CN.md)

### Usage

This example assumes an existing world at `$HOME/terraria/config/MyWorld.wld`. Replace `MyWorld.wld` with your filename, including the extension. To [generate a new world](#generating-a-new-world), omit `world` on the first run.

```sh
docker run --rm -dit \
  --name=terraria \
  -v "$HOME/terraria/config:/config" \
  -e world=MyWorld.wld \
  -p 7777:7777/tcp -p 7777:7777/udp \
  ywpc05/terraria:latest
```

Docker images are available on [Docker Hub](https://hub.docker.com/r/ywpc05/terraria)

### Supported tags and respective `Dockerfile` links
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

### Quick reference
- Where to get help:\
The [TShock Discussions](https://github.com/Pryaxis/TShock/discussions) or the [Terraria Forum](https://forums.terraria.org/index.php?forums/)

- Where to file issues:\
https://github.com/100pangci/terraria/issues

- Maintained by:\
[Henry Skrtich of Bearded.io](https://www.bearded.io/#footer)

- Supported Docker versions:\
[We support the latest release](https://docs.docker.com/engine/release-notes/)

### What is Terraria Server?
A Terraria server provides a platform for players to connect over the internet or other network for multiplayer games of [Terraria](https://terraria.org/).

## How to use

For crossplay on Vanilla 1.4.6 or later, publish the server port over both TCP and UDP.

### Generating a new world
To run without user intervention, Terraria Server needs to be configured to use an already generated world. This means you can use one that you have already generated or you can generate one via docker by running this command:
```
sudo docker run --rm -it -p 7777:7777/tcp -p 7777:7777/udp \
    -v "$HOME/terraria/config:/config" \
    --name=terraria \
    ywpc05/terraria:latest
```
You can then follow the prompts to create a new world.

### Starting your server with a preexisting world
Both Vanilla and TShock check `/config/$world`. For example, `world=MyWorld.wld` requires `/config/MyWorld.wld` inside the container. If the file is missing, the container prints `World file does not exist! Quitting...` and exits. Check the mount and filename case, and omit the `/config/` prefix from `world`.

Vanilla creates `serverconfig.txt` and `banlist.txt` in the mounted directory if they are missing. Keep the directory writable and back it up along with your worlds.

To start a server using an already generated world, use this command:
```
sudo docker run --rm -dit \
  --name=terraria \
  -v "$HOME/terraria/config:/config" \
  -e world=MyWorld.wld \
  -p 7777:7777/tcp -p 7777:7777/udp \
  ywpc05/terraria:latest
```

If the name is in use, check `sudo docker ps -a --filter name=terraria`. Attach to the existing server if it is running. Use a different container name, host port and data directory for a second server.

### Interactive console (vanilla)
The vanilla image forwards the container's stdin to the server console, so you can attach to a running container and type commands directly:
```
sudo docker attach terraria
```
Console commands like `save`, `say <message>`, `kick <player>` and `exit` are handled immediately. Detach with `Ctrl-p Ctrl-q` and the server keeps running.

When the container is stopped (`docker stop` or `docker compose down`), the entrypoint sends `exit` to the server first to request a save and shutdown. Allow enough time for the save to finish. For large worlds, increase `stop_grace_period` in Compose as needed.

### Example Docker Compose file
Here is an example docker-compose file that runs the vanilla server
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
TShock is a server modification for Terraria, written in C#, and based upon the Terraria Server API. It uses JSON for configuration management, and offers several features not present in the Terraria Server normally.

TShock and Vanilla may target different Terraria versions. Check the [TShock release notes](https://github.com/Pryaxis/TShock/releases) for game-version compatibility.

### ywpc05/terraria:vanilla-latest
Vanilla Terraria server is the server software provided by the developers of Terraria. The official server version is checked daily and a new image is built when a new release is detected. Older release lines remain available.

If an update is missing, please [open an issue](https://github.com/100pangci/terraria/issues).

### FAQ
- Can I manage my own plugins for tshock?\
Yes, if you want manage you own plugins for tshock containers, you can add a volume mount to your docker command via `-v <path to plugins folder>:/tshock/ServerPlugins`. If you want to maintain any of the plugins that ship with tshock, you will need to copy them into the ServerPlugins folder. Mounting the plugins folder will override the plugins that ship with tshock.
- I started the container but it keeps asking me to select a world, help?!\
You need to either start the server with an existing world, in which case the server will start automatically. Or you need to run the container interactivly using the -it flag. This will allow you to create a new world.
- The server returns a "System.NullReferenceException" exception when loading a world. Help!\
The server requires a tty connection, so when starting the server via docker run make sure to include the -it flag. Or if running using docker-compose make sure to add tty: true (see this [issue](https://github.com/beardedio/terraria/issues/7))

#### *Notes*
* Please check the [TShock instructions](https://ikebukuro.tshock.co/) for properly installing and configuring your terraria server.
* Any [additional command-line parameters](https://ikebukuro.tshock.co/#/command-line-parameters) can be added to the end of either method for launching a server.  Docker maps the $HOME/terraria/config host folder to /config in the container.
* More information about running a server is available in the [wiki](https://terraria.wiki.gg/wiki/Server).

#### License

The MIT License (MIT)
Copyright (c) 2026 Henry Skrtich
