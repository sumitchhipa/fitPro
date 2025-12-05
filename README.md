# FitPro 🏋️‍♂️  
### Fitness Tracking + ML Workout Recommendation Web App  
**Tech Stack:** Flask (Python), MySQL, HTML/CSS/Bootstrap, Machine Learning (Scikit-Learn)

FitPro is a full-stack fitness tracking application with machine learning–based personalized workout recommendations.  
Users can register, log workouts, track progress and receive AI-based suggestions based on their profile & workout history.


## 🚀 Features
✔ User Authentication (Signup/Login)  
✔ Track & Log Workouts (CRUD)  
✔ ML–Based Workout Recommendation (`model.pkl`)  
✔ Responsive UI (Bootstrap)  
✔ Secure Password Hashing  
✔ MySQL Database Integration  
✔ Webhook/Analytics Event Logging

## 🧱 Tech Stack

| Category | Tools |
|----------|------|
| Backend | Python (Flask) |
| Frontend | HTML, CSS, Bootstrap |
| Database | MySQL |
| Machine Learning | Pandas, Scikit-Learn, Pickle |
| Others | Git, VirtualEnv |


## 📂 Project Structure
├── app.py                  # Main Flask App
├── train_model.py          # ML Model Training Script
├── model.pkl               # Trained Model
├── label_encoder.pkl       # Encoded Labels
├── fitness_data.csv        # Dataset Used for Model
├── templates/              # HTML Files
├── static/                 # CSS/Images/JS
├── requirements.txt        # Python Dependencies
└── README.md               # This File

2️⃣ Install Dependencies

pip install -r requirements.txt

3️⃣ MySQL Setup

Create a database (example name: fitpro_db) and update your credentials in app.py.

Import tables using fitness_data.csv or create a fresh schema based on workouts/users.

4️⃣ Run Flask App

python app.py

👉 Open browser:

http://localhost:5000


🤖 Machine Learning Model

Trained using train_model.py

Uses fitness_data.csv

Encoded using label_encoder.pkl

Final model stored as model.pkl and integrated into Flask route


🔎 You can retrain the model by modifying the dataset and running train_model.py.


📌 Future Improvements

🔸 Deploy on Render / AWS
🔸 Add Analytics Dashboard (Power BI)
🔸 Add Nutrition / Diet Recommendation
🔸 Add Premium Subscription System

🤝 Contributing-
Pull requests are welcome. For major changes, open an issue first to discuss what you’d like to change.

🧾 License - This project is licensed under the MIT License.

💙 If you like this project, consider giving it a ⭐ on GitHub!

