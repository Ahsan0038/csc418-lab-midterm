pipeline {
    agent { label 'fa23-bse-038-docker' }
    options { disableConcurrentBuilds(); skipDefaultCheckout(true) }
    triggers { githubPush() }
    parameters {
        booleanParam(name: 'PUBLISH_HUB', defaultValue: false, description: 'Publish after health check using dockerhub-final-038')
    }
    stages {
        stage('Docker Environment Check') {
            steps {
                deleteDir()
                script {
                    def rev = checkout scm
                    env.REVISION = rev.GIT_COMMIT
                    env.PORTAL_IMAGE = "fa23-bse-038-portal:${env.REVISION}"
                }
                bat 'docker version'
                bat 'docker compose version'
                bat 'docker compose config --quiet'
                bat 'mkdir reports'
            }
        }
        stage('Build') {
            steps { bat 'docker build -t "%PORTAL_IMAGE%" .' }
        }
        stage('Test with Docker') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE', catchInterruptions: false) {
                    bat 'docker run --rm -i "%PORTAL_IMAGE%" python - docker < ci_tests.py > reports/docker.xml'
                }
            }
        }
        stage('Test with Compose') {
            steps {
                bat 'docker compose run --rm -T test python - compose < ci_tests.py > reports/compose.xml'
                script {
                    if (currentBuild.currentResult != 'SUCCESS') {
                        error('Docker tests failed. Deployment blocked.')
                    }
                }
            }
        }
        stage('Deploy') {
            steps {
                bat 'docker volume create fa23-bse-038-portal-data'
                bat 'docker compose up -d --no-build --pull never portal'
            }
        }
        stage('Health Check') {
            steps {
                timeout(time: 2, unit: 'MINUTES') {
                    retry(12) {
                        sleep time: 5, unit: 'SECONDS'
                        powershell '''
                            $id = docker compose ps -q portal
                            if (!$id) { throw "Portal is not running" }
                            $status = docker inspect --format '{{.State.Health.Status}}' $id
                            Write-Host "Portal status $status"
                            if ($status -ne 'healthy') { throw "Waiting for healthy portal" }
                            $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 -Uri http://127.0.0.1:5000/
                            Write-Host "Portal HTTP $($r.StatusCode)"
                            if ($r.StatusCode -ne 200) { throw "Portal HTTP check failed" }
                        '''
                    }
                }
            }
        }
    }
    post {
        always {
            script {
                if (fileExists('reports/docker.xml') || fileExists('reports/compose.xml')) {
                    junit testResults: 'reports/*.xml'
                }
            }
        }
        success {
            script {
                if (params.PUBLISH_HUB) {
                    withCredentials([usernamePassword(credentialsId: 'dockerhub-final-038', usernameVariable: 'HUB_USER', passwordVariable: 'HUB_TOKEN')]) {
                        powershell '''
                            $ErrorActionPreference = "Stop"
                            $env:DOCKER_CONFIG = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
                            New-Item -ItemType Directory -Path $env:DOCKER_CONFIG | Out-Null
                            try {
                                $env:HUB_TOKEN | docker login --username $env:HUB_USER --password-stdin
                                if ($LASTEXITCODE) { throw "Login failed" }
                                $tag = "$env:HUB_USER/fa23-bse-038-portal:$($env:REVISION)"
                                docker tag $env:PORTAL_IMAGE $tag
                                if ($LASTEXITCODE) { throw "Tag failed" }
                                docker push $tag
                                if ($LASTEXITCODE) { throw "Push failed" }
                                Write-Host "https://hub.docker.com/r/$env:HUB_USER/fa23-bse-038-portal"
                            } finally {
                                Remove-Item -LiteralPath $env:DOCKER_CONFIG -Recurse -Force
                            }
                        '''
                    }
                }
            }
        }
    }
}
