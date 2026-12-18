# SSHark Week

Demos of Positron Remote SSH against an EC2 host, using every recorded shark bite in Australia since 1791: a database that only the host can reach, a Shiny app forwarded to the laptop, a job that survives disconnecting, and a download that's faster from the data center.

## Set up the host

Spin up an instance with wand (see `positron-wiki/dev-notes/remote-ssh-aws.qmd`), using the AWS profile that can create EC2 instances. The newest `pwb-prereqs-ubuntu-22*` AMI is arm64, so use an arm64 instance type:

```bash
AWS_PROFILE=ide wand create aws-single-server -c instance_type=t4g.2xlarge
```

Interrupting wand once the instance ID shows up is fine. `ssh` and Positron also need `AWS_PROFILE=ide` in their environment, since the SSM `ProxyCommand` uses it. Then on the instance:

```bash
ssh ubuntu@<instance-id>
git clone https://github.com/austin3dickey/ssh-demo.git
./ssh-demo/ec2-demos/setup_host.sh
```

This installs Postgres (listening on localhost only), creates a `sharks` database, runs `uv sync`, and loads the shark data into an `incidents` table.

In Positron, connect to `ubuntu@<instance-id>` and open the `ssh-demo/ec2-demos` folder so Positron picks up its `.venv`.

For the disconnect demo, set `"kernelSupervisor.shutdownTimeout": "4"` in your Positron user settings first. With the default (`"immediately"`), closing the window shuts down the remote Python session and the job with it.

## Demos

**Database only reachable from the host.** The instance is in a private subnet and Postgres only listens on its localhost, so from the laptop there's no way to reach it. In the remote window, add a PostgreSQL connection in Data Connections (host `localhost`, port `5432`, database `sharks`, user `ubuntu`, password `demo`) and open the `incidents` table. Then run `database.py` line by line. The same setup works for data that isn't allowed to leave a server, like patient records: it stays on the host, and only what you display comes back to the laptop. The data is a little messy (`Injured` vs. `injured`, `Qld` vs. `QLD`), which is handy for showing off the Data Explorer.

**Web app.** Open `app.py` and press the Run Shiny App button. Positron forwards the port and the app shows up in the Viewer, even though it's querying a database the laptop can't reach.

**Disconnect and reconnect.** Run `long_job.py` in the Console. It takes about 11 minutes and prints a timestamp per batch. Drop wifi, or close the window (needs the setting above), wait a minute or two, then reconnect and reopen the folder. The Console reattaches to the same session and the batch count has kept climbing. The Variables pane doesn't update while the job runs, so point at the timestamps instead. Closing the window stops anything running in a terminal, like the Shiny app, so do this demo after the web app.

**Download speed.** Run `uv run python download_speed.py` in a terminal on the laptop, then in the remote window's terminal. It downloads one ~470 MB month of NYC taxi data from S3 via CloudFront and prints the throughput.

## Tear down

```bash
AWS_PROFILE=ide wand destroy aws-single-server <your-name>
```

## Data

The [Australian Shark-Incident Database](https://github.com/cjabradshaw/AustralianSharkIncidentDatabase) public version v12 from Taronga Conservation Society Australia ([doi:10.5281/zenodo.24814427](https://doi.org/10.5281/zenodo.24814427)), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Described in Riley MJ et al. (2022) [The Australian Shark-Incident Database for quantifying temporal and spatial patterns of shark-human conflict](https://doi.org/10.1038/s41597-022-01453-9), *Scientific Data* 9: 378. `load_data.py` drops empty rows and columns and renames columns to snake_case; values are otherwise unchanged.
