// Part (c): Jenkins pipeline - Build, Push and Deploy the prediction container
//
// Before running:
//   1. Change DOCKERHUB_USER below to YOUR Docker Hub username.
//   2. In Jenkins, add a "Username with password" credential with
//      ID = dockerhub-credentials  (username = Docker Hub username,
//      password = Docker Hub access token).

pipeline {
    agent any

    environment {
        DOCKERHUB_USER = 'your-dockerhub-username'      // <-- change this
        IMAGE_NAME     = 'cicd-build-predictor'
        IMAGE_TAG      = "${env.BUILD_NUMBER}"          // a new tag for every build
        FULL_IMAGE     = "${DOCKERHUB_USER}/${IMAGE_NAME}"
    }

    stages {

        stage('Build Docker Image') {
            steps {
                // Build the image from the Dockerfile (Part a) with two tags
                sh 'docker build -t $FULL_IMAGE:$IMAGE_TAG -t $FULL_IMAGE:latest .'
                sh 'docker images $FULL_IMAGE'
            }
        }

        stage('Push Docker Image') {
            steps {
                // Read the Docker Hub login from Jenkins Credentials Manager
                withCredentials([usernamePassword(credentialsId: 'dockerhub-credentials',
                                                  usernameVariable: 'DOCKERHUB_USERNAME',
                                                  passwordVariable: 'DOCKERHUB_TOKEN')]) {
                    sh 'echo "$DOCKERHUB_TOKEN" | docker login -u "$DOCKERHUB_USERNAME" --password-stdin'
                    sh 'docker push $FULL_IMAGE:$IMAGE_TAG'
                    sh 'docker push $FULL_IMAGE:latest'
                }
            }
            post {
                always {
                    sh 'docker logout || true'
                }
            }
        }

        stage('Deploy Application') {
            steps {
                // Run the image from Docker Hub with the Compose file (Part b)
                sh 'mkdir -p test/output'
                sh 'docker compose pull'
                sh 'docker compose up --no-build --abort-on-container-exit --exit-code-from predictor'
                sh 'echo "===== First 10 predictions =====" && head -n 11 test/output/predictions.csv'
            }
            post {
                always {
                    sh 'docker compose down || true'
                    archiveArtifacts artifacts: 'test/output/predictions.csv', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        success { echo 'Pipeline executed successfully' }
        failure { echo 'Pipeline execution failed' }
    }
}
