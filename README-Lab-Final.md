# CSC418 Lab Final | Assignment Submission Portal

**Muhammad Ahsan · FA23-BSE-038 · COMSATS University Islamabad, Attock Campus**

[Source repository](https://github.com/Ahsan0038/csc418-lab-midterm) · [Portal](http://127.0.0.1:5000/) · [Local Jenkins job](http://localhost:9090/job/fa23-bse-038-lab-final/)

The portal accepts a student name, registration number, assignment title and HTTP or HTTPS link. The Python server stores records in SQLite. Jenkins builds a new image for each revision and deploys it only after the Docker and Compose tests pass.

## Before running

Use PowerShell in the repository root. Start Docker Desktop in Linux container mode. The examples use Git, Docker and Compose v2. For a fresh checkout, run the following commands once.

```powershell
git clone https://github.com/Ahsan0038/csc418-lab-midterm.git CSC418_Lab_Final
Set-Location .\CSC418_Lab_Final
docker version
docker compose version
```

Use one portal at a time because both methods publish port 5000. If the Compose portal is already running, use the verification commands below to inspect it. For a separate standalone demonstration, stop the Compose project with `docker compose down` first.

| Setting | Value in the container |
| --- | --- |
| Listening address | `0.0.0.0` |
| PORT | `5000` |
| DATA_DIR | `/data` |
| Database | `/data/submissions.db` |
| Named volume | `fa23-bse-038-portal-data` |

## Method 1. Dockerfile and docker run

The Dockerfile uses Python 3.12 slim. The application and tests use the standard library.

```powershell
docker build -t fa23-bse-038-portal:v1 .
docker run --rm fa23-bse-038-portal:v1 python -m unittest -v
docker volume create fa23-bse-038-portal-data
docker run -d --name fa23-bse-038-portal -p 127.0.0.1:5000:5000 -e PORT=5000 -e DATA_DIR=/data -v fa23-bse-038-portal-data:/data fa23-bse-038-portal:v1
```

Open the portal, save a submission and note its title. Replace the container using the same volume.

```powershell
docker stop fa23-bse-038-portal
docker rm fa23-bse-038-portal
docker run -d --name fa23-bse-038-portal -p 127.0.0.1:5000:5000 -e PORT=5000 -e DATA_DIR=/data -v fa23-bse-038-portal-data:/data fa23-bse-038-portal:v1
```

Refresh the page and check that the title is still present. Free the port before starting Compose.

```powershell
docker stop fa23-bse-038-portal
docker rm fa23-bse-038-portal
```

## Method 2. Docker Compose

Create the external volume once if starting here. The portal service builds the image and mounts the volume. The test service runs the same three tests in a temporary container.

```powershell
docker volume create fa23-bse-038-portal-data
docker compose up -d --build
docker compose run --rm test
docker compose ps
```

Save an entry in the portal. Restart the project and refresh the page after the service becomes healthy.

```powershell
docker compose down
docker compose up -d
docker compose ps
```

Check that the entry remains. Compose removes project containers and the default network on shutdown. The `-v` option also removes Compose-managed named volumes and attached anonymous volumes. The portal volume is declared external, so Compose leaves it intact even with `down -v`.

## Check the running deployment

```powershell
docker compose ps
docker volume ls
docker volume inspect fa23-bse-038-portal-data
docker inspect --format '{{.State.Health.Status}}' (docker compose ps -q portal)
(Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:5000/).StatusCode
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/submissions
```

Expect a healthy container, HTTP 200 for the home page and the previously saved entries from the API.

## Jenkins and GitHub

1. Install the Pipeline, Git, GitHub and JUnit plugins. Connect the Windows agent labelled `fa23-bse-038-docker`. The agent needs Git and access to Docker Desktop and Compose.
2. Configure `fa23-bse-038-lab-final` as **Pipeline script from SCM**. Select Git, the repository above, branch `*/main` and script path `Jenkinsfile`.
3. Enable **GitHub hook trigger for GITScm polling**. Send GitHub push events as JSON to the HTTPS relay URL ending in `/github-webhook/`. Keep the relay running during the demonstration. Restrict the endpoint to webhook requests and configure signature verification. Keep credentials out of Git.
4. Push a change to main. Check GitHub's recent deliveries and verify the Jenkins build cause says **Started by GitHub push**. This lab uses local deployment with `PUBLISH_HUB` disabled.

| Stage | Check |
| --- | --- |
| Docker Environment Check | Check out the revision, print Docker and Compose versions and validate the Compose file. |
| Build | Tag the portal image with the full commit SHA. |
| Test with Docker | Run the suite inside the built image and write `reports/docker.xml`. |
| Test with Compose | Run the suite with the Compose test service and write `reports/compose.xml`. |
| Deploy | Update the portal using the tested image and the existing volume only after both suites pass. |
| Health Check | Wait up to two minutes for healthy container status and HTTP 200. Fail the build if either condition remains unmet. |

Each test uses a temporary database. A valid submission must return 201 and appear in the saved list. A missing registration number or invalid URL must return 400 without storing a record. Both test containers use `--rm`. Jenkins publishes the six JUnit results even when a test fails.

## Failure and recovery demonstration

| Build | Revision | Result |
| --- | --- | --- |
| [#8](http://localhost:9090/job/fa23-bse-038-lab-final/8/) | [2c99849](https://github.com/Ahsan0038/csc418-lab-midterm/commit/2c99849) | GitHub triggered the passing build. I saved a third record called Build 8 Persistence Test. |
| [#9](http://localhost:9090/job/fa23-bse-038-lab-final/9/) | [54d8955](https://github.com/Ahsan0038/csc418-lab-midterm/commit/54d8955) | The successful POST returned 200 instead of 201. Both suites caught the defect. Jenkins skipped Deploy and Health Check. |
| [#10](http://localhost:9090/job/fa23-bse-038-lab-final/10/) | [9b615c2](https://github.com/Ahsan0038/csc418-lab-midterm/commit/9b615c2) | Restoring 201 allowed deployment. The healthy image tag matched the corrected revision and all three records remained visible. |

The Jenkins links require the local controller. To review the exact change without modifying the running portal, use `git show 54d8955 -- portal.py` and `git show 9b615c2 -- portal.py`.
