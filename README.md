# CSC418 Lab Final — Muhammad Ahsan (FA23-BSE-038)

Use PowerShell in the root of the midterm repository with Docker Desktop running Linux containers. The portal reads PORT and DATA_DIR. The image defaults to port 5000 and /data/submissions.db. Both methods use the same named volume. Run one portal at a time.

## Dockerfile

```powershell
docker build -t fa23-bse-038-portal:v1 .
docker run --rm fa23-bse-038-portal:v1 python -m unittest -v
docker volume create fa23-bse-038-portal-data
docker run -d --name fa23-bse-038-portal -p 127.0.0.1:5000:5000 -v fa23-bse-038-portal-data:/data fa23-bse-038-portal:v1
```

Save a submission at http://localhost:5000. Recreate the portal and refresh the page to check the same entry.

```powershell
docker stop fa23-bse-038-portal
docker rm fa23-bse-038-portal
docker run -d --name fa23-bse-038-portal -p 127.0.0.1:5000:5000 -v fa23-bse-038-portal-data:/data fa23-bse-038-portal:v1
```

After checking, stop and remove this standalone container again before using Compose.

## Docker Compose

```powershell
docker volume create fa23-bse-038-portal-data
docker compose up -d --build
docker compose run --rm test
docker compose ps
docker compose down
docker compose up -d
docker volume ls
docker volume inspect fa23-bse-038-portal-data
```

Refresh the portal after restarting. Compose uses an external volume. The -v option removes Compose-managed volumes but leaves this external volume alone. Tests use temporary databases without mounting portal data.

## Jenkins

Use the Git, GitHub, Pipeline and JUnit plugins. The Windows agent labelled fa23-bse-038-docker needs Git, Docker Desktop and Compose. Set the Pipeline job to Pipeline script from SCM, Git, the midterm repository, the active branch and Jenkinsfile. Enable GitHub hook trigger for GITScm polling. Configure GitHub push events to the HTTPS relay endpoint ending in /github-webhook/ and keep the relay running. Verify delivery and automatic execution on a fresh push. Restrict the relay to the webhook route and use a shared webhook secret configured in GitHub and Jenkins. Keep secrets out of Git.

The image tag is the Git commit SHA. The pipeline streams ci_tests.py to Python inside each temporary container. Jenkins publishes two JUnit suites, each running the same three tests. Both test commands use --rm. The production volume is attached only to the portal. A failed test blocks deployment. The final stage checks Docker health and HTTP 200.

For an optional Docker Hub push, create username/password credential dockerhub-038 with a Docker Hub username and write token. Create the fa23-bse-038-portal repository in that account. Change the PUBLISH_HUB default to true in Jenkinsfile and ensure the job parameter is enabled before the demonstration. Only trusted commits should run with publishing enabled.

## Demonstration

Push a working revision, record its SHA and save a new submission. Temporarily disable the URL validation condition in portal.py and push. Verify failing tests, skipped deployment, unchanged portal image and retained submission. Restore the condition and push. Verify successful tests, updated image, healthy response and the same saved submission. Retain the webhook delivery, build history, test reports and persistence screenshots.

## Lab Final Examination
[Complete Lab Final Instructions](README-Lab-Final.md)
