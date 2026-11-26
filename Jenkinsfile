pipeline {
  agent any
  environment {
    IMAGE_NAME = 'campushub'
    IMAGE_TAG = "${BUILD_NUMBER}"
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Install dependencies') {
      steps { sh 'python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt' }
    }
    stage('Unit tests') {
      steps { sh '. .venv/bin/activate && pytest -q' }
    }
    stage('Build container') {
      steps { sh 'docker build -t ${IMAGE_NAME}:${IMAGE_TAG} .' }
    }
    stage('Image scan') {
      steps { sh 'trivy image --exit-code 0 --severity HIGH,CRITICAL ${IMAGE_NAME}:${IMAGE_TAG}' }
    }
  }
  post {
    always { archiveArtifacts artifacts: 'pytest-results.xml', allowEmptyArchive: true }
    success { echo 'Build, tests and image build completed.' }
    failure { echo 'Pipeline failed. Review the stage logs before deployment.' }
  }
}
