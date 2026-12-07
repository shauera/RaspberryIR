# RaspberryIR

Raspberry Pi side of [HomeControl](https://github.com/shauera/HomeControl). The Pi subscribes to the Pub/Sub topic `ControlCommands` and transmits infrared with pigpio.

## What runs

`startup_systemd/ir-controller.service` starts `GooglePublishSubscribe.py` at boot. The unit's `ExecStart` is `/usr/bin/python` on that script, with working directory `/home/shalom/MyPojects/IRControl`. The script loads the gitignored subscriber key file `homecontrol_dde07_subscriber_private_key_on_rapsberry_pi`, subscribes to `projects/homecontrol-dde07/subscriptions/ControlCommands-sub`, and calls `irrp.main` to send on GPIO 17.

The authoritative IR codes live in the Firebase Realtime Database at `/ir_codes`. Backup export and restore instructions are in [HomeControl](https://github.com/shauera/HomeControl), section "Backing up and restoring IR codes" (`database/ir_codes.rtdb.json`). The listener always gets timings in the Pub/Sub message, so `AllCodesCombined.ircodes` is the fallback code store and is only read for manual playback with `irrp.py`. The file uses the names `allOn` and `allOff` where the database uses keys `1` and `2`.

`irrp.py` is the recorder and transmitter. Older experiments, ir-slinger notes, and the original recordings are in git history before this removal, at the merge of pull request #11 ([`03c98ee`](https://github.com/shauera/RaspberryIR/commit/03c98ee93a8b65a06ef27e382219d7bb4b8f3d35)).

## Useful commands

Commands below are the ones that were actually used to build pigpio, start `pigpiod`, and exercise the IR scripts, plus the service and `irrp.py` invocations this repo is run with. The checked-in shell history had no `pip`, `gcloud`, or `systemctl` lines.

### pigpio

Python bindings need setuptools before `make install`:

```bash
sudo apt-get update
sudo apt install python-setuptools python3-setuptools
```

Install from git (the tree that was kept):

```bash
git clone https://github.com/joan2937/pigpio.git
cd pigpio
make
sudo make install
```

The same build was also done from the master zip:

```bash
wget https://github.com/joan2937/pigpio/archive/master.zip
unzip master.zip
cd pigpio-master
make
sudo make install
```

Upstream checks that were run from that tree after install:

```bash
sudo ./x_pigpio
./x_pigpio.py
./x_pigpiod_if2
```

`startup_systemd/README.md` points at pigpio's `util/readme.md` for running the daemon at boot.

### pigpiod

`irrp.py` talks to the pigpio daemon. Start it, confirm it, and stop it:

```bash
sudo pigpiod
ps -ef | grep pig
sudo killall pigpiod
```

### Record and play IR codes

Transmitter GPIO on this Pi is 17. The VS Code record config uses receiver GPIO 27. Ids after `-f` are the codes to record or send. Manual playback reads `AllCodesCombined.ircodes`; the listener always sends the timings from the message instead.

```bash
python3 irrp.py -r -g27 -frecordings.txt newRecording
python3 irrp.py -p -g17 -fAllCodesCombined.ircodes allOn
```

### Listener service

Install the unit from this repo, then enable, start, and inspect it:

```bash
sudo cp ./startup_systemd/ir-controller.service /lib/systemd/system/ir-controller.service
sudo systemctl daemon-reload
sudo systemctl enable ir-controller.service
sudo systemctl start ir-controller.service
sudo systemctl status ir-controller.service
journalctl -u ir-controller.service
```

Copy and enable are the steps in `startup_systemd/README.md`. The unit file's working directory has to match the checkout on the Pi.
