# EC2 remote SSH demos

Demos of Positron Remote SSH against an EC2 host: a database that only the host can reach, a Shiny app forwarded to the laptop, a job that survives disconnecting, and a download that's faster from the data center.

## Set up the host

Spin up an instance with `wand create aws-single-server` (see `positron-wiki/dev-notes/remote-ssh-aws.qmd`). Interrupting wand once the instance ID shows up is fine. Then on the instance:

```bash
ssh ubuntu@<instance-id>
git clone https://github.com/austin3dickey/ssh-demo.git
./ssh-demo/ec2-demos/setup_host.sh
```

This installs Postgres (listening on localhost only), creates a `clinic` database with synthetic patient data, and runs `uv sync`.

In Positron, connect to `ubuntu@<instance-id>` and open the `ssh-demo/ec2-demos` folder so Positron picks up its `.venv`.

For the disconnect demo, set `"kernelSupervisor.shutdownTimeout": "4"` in your Positron user settings first. With the default (`"immediately"`), closing the window shuts down the remote Python session and the job with it.

## Demos

**Database only reachable from the host.** The instance is in a private subnet and Postgres only listens on its localhost, so from the laptop there's no way to reach it. In the remote window, add a PostgreSQL connection in Data Connections (host `localhost`, port `5432`, database `clinic`, user `ubuntu`, password `demo`) and browse the tables. Then run `database.py` line by line. The patients table holds names, birth dates and MRNs (all fake): that data never leaves the host, and only what you display comes back to the laptop.

**Web app.** Open `app.py` and press the Run Shiny App button. Positron forwards the port and the app shows up in the Viewer, even though it's querying a database the laptop can't reach.

**Disconnect and reconnect.** Run `long_job.py` in the Console. It takes about 11 minutes and prints a timestamp per batch. Drop wifi, or close the window (needs the setting above), wait a minute or two, then reconnect and reopen the folder. The Console reattaches to the same session and the batch count has kept climbing. The Variables pane doesn't update while the job runs, so point at the timestamps instead.

**Download speed.** Run `uv run python download_speed.py` in a terminal on the laptop, then in the remote window's terminal. It downloads one ~470 MB month of NYC taxi data from S3 via CloudFront and prints the throughput.

## Tear down

```bash
wand destroy aws-single-server <your-name>
```
