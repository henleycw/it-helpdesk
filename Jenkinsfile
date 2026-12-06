
pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'henleycw/it-helpdesk'
        DOCKER_CREDENTIALS_ID = 'henleycw-dockerhub'
        KUBECONFIG = credentials('henleycw-225')
        IMAGE_TAG = "build-${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Test and Static Code Analysis') {
            agent {
                docker {
                    image 'python:3.11-slim'
                }
            }
            steps {
                sh '''
                    export PYTHONUSERBASE="$WORKSPACE/.python-user"
                    export PATH="$PYTHONUSERBASE/bin:$PATH"

                    python -m pip install --user --no-cache-dir -r requirements.txt

                    python -m pytest -v

                    python -m flake8 app.py test_app.py
                '''
            }
        }

        stage('Build and Push Docker Image') {
            steps {
                script {
                    def appImage = docker.build(
                        "${DOCKER_IMAGE}:${IMAGE_TAG}"
                    )

                    docker.withRegistry(
                        'https://index.docker.io/v1/',
                        "${DOCKER_CREDENTIALS_ID}"
                    ) {
                        appImage.push()
                        appImage.push('latest')
                    }
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh """
                    sed -i 's|${DOCKER_IMAGE}:latest|${DOCKER_IMAGE}:${IMAGE_TAG}|' kubernetes/deployment.yaml

                    kubectl apply -f kubernetes/deployment.yaml

                    kubectl rollout status deployment/it-helpdesk --timeout=180s

                    kubectl get pods
                    kubectl get services
                """
            }
        }
    }

    post {
        success {
            echo 'IT Help Desk CI/CD pipeline completed successfully!'
        }

        failure {
            echo 'The pipeline failed. Review the stage logs to identify the problem.'
        }
    }
}
