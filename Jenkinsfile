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
                script {
                    if (isUnix()) {
                        sh 'python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt'
                    } else {
                        bat '"C:\\Users\\ACER\\AppData\\Local\\Python\\pythoncore-3.14-64\\python.exe" -m venv venv && venv\\Scripts\\pip install -r requirements.txt'
                    }
                }
            }
        }
        stage('Run Python Unit Tests') {
            steps {
                script {
                    if (isUnix()) {
                        sh '. venv/bin/activate && python3 -m unittest discover -s tests -v'
                    } else {
                        bat 'venv\\Scripts\\python -m unittest discover -s tests -v'
                    }
                }
            }
        }
    }
}