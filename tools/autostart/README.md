[Autostart](https://learn.sparkfun.com/tutorials/how-to-run-a-raspberry-pi-program-on-startup/all#method-2-autostart)

```
mkdir /home/pi/.config/autostart
nano /home/pi/.config/autostart/clock.desktop
```

### How to Stop the Program
```
sudo ps -ax | grep python
sudo kill <PID>
```
