pipeline {
    agent any
    stages {
        stage('Checkout Code') {
            steps {
                checkout scm
            }
        }
        stage('Install Dependencies') {
            steps {
                sh 'python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt'
            }
        }
        stage('Run Python Unit Tests') {
            steps {
                sh '. venv/bin/activate && python3 -m unittest discover -s tests -v'
            }
        }
    }
}
