pipeline {
    agent any

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    triggers {
        pollSCM('H/5 * * * *')
    }

    environment {
        PYTHONUNBUFFERED = '1'
    }

    stages {
        stage('SCM Checkout') {
            steps {
                deleteDir()
                checkout scm
            }
        }

        stage('Environment Setup') {
            steps {
                sh '''
                    /usr/local/bin/uv venv --python 3.11.18 --seed .venv
                    .venv/bin/python --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    .venv/bin/python -m pip install -r requirements.txt
                    .venv/bin/python -m pip check
                '''
            }
        }

        stage('Code Linting') {
            steps {
                sh '''
                    .venv/bin/python -m compileall -q app database tests run.py
                    .venv/bin/python -m flake8 app database tests run.py --count --select=E9,F63,F7,F82 --show-source --statistics
                '''
            }
        }

        stage('Automated Tests') {
            steps {
                sh '''
                    mkdir -p reports
                    .venv/bin/python -m pytest tests/ -v --cov=app --cov=database --cov-report=term-missing --cov-report=html:reports/htmlcov --cov-report=xml:reports/coverage.xml --junitxml=reports/test-results.xml
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh 'docker compose build'
            }
        }

        stage('Docker Deployment') {
            steps {
                sh 'docker compose up -d'
                sh 'docker compose ps'
            }
        }

        stage('Deployment Verification') {
            steps {
                sh '''
                    curl --fail --retry 10 --retry-delay 2 --retry-connrefused http://127.0.0.1:5000/api/health
                    curl --fail http://127.0.0.1:5000/api/books
                '''
            }
        }

    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
            junit testResults: 'reports/test-results.xml'
        }

        success {
            echo "CI/CD Pipeline completed successfully."
        }

        failure {
            echo "CI/CD Pipeline failed. Check console output."
        }
    }
}
