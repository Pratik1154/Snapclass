
# Libraries 

import dlib
import numpy as np
import face_recognition_models
from sklearn.svm import SVC
import streamlit as st 

from src.database.db import get_all_students

@st.cache_resource
def load_dlib_models():
    detector =  dlib.get_frontal_face_detector() #Number of faces ex-green box

    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()  #Gives landmarks of the face 
    )

    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )

    return detector, sp, facerec

def get_face_embeddings(image_np):
    detector, sp, facerec = load_dlib_models()
    faces = detector(image_np, 1)      #Number process the image resizing,rotating but consume more gpus and cpus therefore set to 1 more number can improve results 

    encodings = [] # face embeded points from the image 

    for face in faces:
        shape = sp(image_np, face) # take face by face 
        face_descriptor = facerec.compute_face_descriptor(image_np, shape, 1) #128 number embedding

        encodings.append(np.array(face_descriptor))

    return encodings


@st.cache_resource
def get_trained_model():
    X = [] #embiddings of numbers of students 
    y = [] # students id to know which embiddings are belonging to which students 


    student_db = get_all_students()

    if not student_db:
        return None
    
    for student in student_db:
        embedding = student.get('face_embedding')

        if embedding:
            X.append(np.array(embedding))
            y.append(student.get('student_id'))
    
    if len(X)==0:
        return 0
    
    clf = SVC(kernel='linear', probability=True, class_weight='balanced')

    try:
        clf.fit(X, y)
    except ValueError:
        pass

    return {'clf': clf, 'X':X, "y":y}

def train_classifier():
    st.cache_resource.clear()
    model_data = get_trained_model()
    return bool(model_data)

def predict_attendance(class_image_np):
    encodings = get_face_embeddings(class_image_np)

    detected_student = {}

    model_data = get_trained_model()

    if not model_data:
        return detected_student, [], len(encodings)
    
    X_train = model_data['X']
    y_train = model_data['y']

    all_students = sorted(list(set(y_train)))

    resemblance_threshold = 0.55  # Slightly lower for better recognition

    for encoding in encodings:
        best_match_score = float('inf')
        best_match_student = None
        
        # Compare against all students and find the best match
        for i, train_embedding in enumerate(X_train):
            distance = np.linalg.norm(train_embedding - encoding)
            if distance < best_match_score:
                best_match_score = distance
                best_match_student = y_train[i]
        
        # Only mark as detected if match is confident enough
        if best_match_score <= resemblance_threshold and best_match_student is not None:
            detected_student[int(best_match_student)] = True
            
    return detected_student, all_students, len(encodings)