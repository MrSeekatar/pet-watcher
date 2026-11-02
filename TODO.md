# TODOs

- [ ] Set camera to RGB when created
- [ ] No need to copy on `findContours`

[AI Camera](https://www.raspberrypi.com/documentation/accessories/ai-camera.html)

```bash
sudo apt install imx500-all
```

- [ ] Send hourly status email if nothing was sent within time_limit_minutes
- [ ] Add commands that can be sent via email. Must be from the first email in the email_to list.
  - [x] `petwatcher: help` - send list of commands
  - [x] `petwatcher: status` - send current status (motions detected, etc)
  - [x] `petwatcher: config` - send current configuration, all config values, time
  - [x] `petwatcher: logs` - send the recent lines of the application log
  - [ ] `petwatcher: send` - send an image immediately
  - [ ] `petwatcher: restart` - restart the petwatcher program
  - [ ] `petwatcher: set email_to email[,email]` - set list of emails to notify
  - [ ] `petwatcher: set email_subject subject` set email subject
  - [ ] `petwatcher: set email_polling_minutes N]` - how often to check email for commands
  - [ ] `petwatcher: set image_delay_seconds N` - set delay between images
  - [ ] `petwatcher: set time_limit_minutes N` - set time limit for monitoring
  - [ ] `petwatcher: set min_hour N` - set active monitoring hours
  - [ ] `petwatcher: set max_hour N` - set active monitoring hours
