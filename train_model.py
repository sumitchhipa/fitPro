# train_model.py
def predict_goal(age, weight, height):
    bmi = weight / ((height / 100) ** 2)

    if bmi < 18.5:
        goal = "gain"
        advice = "You are underweight. Focus on a calorie surplus diet and strength training 💪"
    elif 18.5 <= bmi <= 24.9:
        goal = "fitness"
        advice = "You are fit! Maintain your balance with regular workouts and nutrition 🧘‍♂️"
    elif 25 <= bmi <= 29.9:
        goal = "strength"
        advice = "You are slightly overweight. Focus on resistance training and core workouts 🏋️"
    else:
        goal = "loss"
        advice = "You are overweight. Prioritize calorie deficit and cardio exercises 🏃‍♂️"

    return goal, advice

print("✅ Logic function 'predict_goal' ready to use!")
