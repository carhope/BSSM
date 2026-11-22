
import numpy as np
import matplotlib.pyplot as plt
from sklearn.neighbors import KNeighborsClassifier
from sklearn import metrics

# 미션 1. 데이터 준비

train_data = np.array([
    [158, 62, 0],
    [162, 66, 0],
    [165, 64, 0],
    [160, 70, 0],
    [155, 60, 0],
    [168, 68, 0],
    [163, 72, 0],
    [157, 65, 0],
    [170, 71, 0],
    [161, 63, 0],
    [172, 78, 1],
    [178, 82, 1],
    [175, 80, 1],
    [169, 74, 1],
    [181, 86, 1],
    [174, 77, 1],
    [183, 90, 1],
    [176, 84, 1],
    [167, 79, 1],
    [179, 88, 1]
])

test_data = np.array([
    [164, 67, 0],
    [159, 61, 0],
    [167, 69, 0],
    [162, 74, 0],
    [156, 63, 0],
    [171, 75, 1],
    [173, 79, 1],
    [177, 83, 1],
    [168, 73, 1],
    [182, 87, 1]
])

X_train = train_data[:, :2]
y_train = train_data[:, 2]
X_test = test_data[:, :2]
y_test = test_data[:, 2]

print("X_train:", X_train.shape)
print("y_train:", y_train.shape)
print("X_test:", X_test.shape)
print("y_test:", y_test.shape)


# 미션 2. 데이터 시각화

plt.scatter(
    X_train[y_train == 0, 0],
    X_train[y_train == 0, 1],
    color="green",
    label="Female"
)

plt.scatter(
    X_train[y_train == 1, 0],
    X_train[y_train == 1, 1],
    color="blue",
    label="Male"
)

plt.xlabel("Height (cm)")
plt.ylabel("Waist (cm)")
plt.title("kNN Training Data")
plt.legend()
plt.grid(True)
plt.show()


# 미션 3~4. 모델 만들기 및 훈련

knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(X_train, y_train)


# 미션 5. 시험 데이터 평가

y_pred = knn.predict(X_test)
accuracy = metrics.accuracy_score(y_test, y_pred)

print("\n예측값:", y_pred)
print("실제값:", y_test)
print("정확도:", accuracy)

wrong = np.where(y_pred != y_test)[0]

for i in wrong:
    print("틀린 손님 번호:", i + 1)
    print("키, 허리둘레:", X_test[i])
    print("예측:", y_pred[i], "실제:", y_test[i])


# 미션 6. 혼동행렬과 분류 리포트

cm = metrics.confusion_matrix(y_test, y_pred)

print("\n혼동행렬:")
print(cm)

print("\n분류 리포트:")
print(metrics.classification_report(
    y_test,
    y_pred,
    target_names=["여자", "남자"],
    zero_division=0
))

TN, FP, FN, TP = cm.ravel()

print("TP:", TP)
print("FN:", FN)
print("FP:", FP)
print("TN:", TN)


# 미션 7. 가장 좋은 k 찾기

k_range = range(1, 10)
scores = []

for k in k_range:
    model = KNeighborsClassifier(n_neighbors=k)
    model.fit(X_train, y_train)

    prediction = model.predict(X_test)
    score = metrics.accuracy_score(y_test, prediction)

    scores.append(score)
    print(f"k={k}, 정확도={score:.2f}")

best_score = max(scores)
best_k = [k for k, score in zip(k_range, scores)
          if score == best_score]

print("최고 정확도:", best_score)
print("최고 정확도의 k:", best_k)

# 같은 정확도라면 너무 작은 k보다
# 주변 여러 데이터를 참고하는 k=7을 선택하겠다.

plt.plot(k_range, scores, marker="o")
plt.xlabel("k")
plt.ylabel("Accuracy")
plt.title("Accuracy by k")
plt.grid(True)
plt.show()


# 미션 8. 고객 분류 프로그램

# 예시 확률을 확인하기 위해 k=3 사용
knn3 = KNeighborsClassifier(n_neighbors=3)
knn3.fit(X_train, y_train)

classes = {0: "여자", 1: "남자"}

while True:
    height_input = input("\n키(cm), 종료하려면 '종료': ")

    if height_input == "종료":
        print("프로그램 종료")
        break

    try:
        height = int(height_input)
        waist = int(input("허리둘레(cm): "))
    except ValueError:
        print("숫자를 입력하세요.")
        continue

    new_data = np.array([[height, waist]])

    prediction = knn3.predict(new_data)[0]
    probabilities = knn3.predict_proba(new_data)[0]

    print("예측 결과:", classes[prediction])

    for label, probability in zip(knn3.classes_, probabilities):
        print(f"{classes[label]} 비율: {probability:.2f}")

    # 가까운 이웃 3명의 정보
    distances, indices = knn3.kneighbors(new_data)

    print("가장 가까운 이웃 3명:")
    for idx, dist in zip(indices[0], distances[0]):
        print(
            "키:", X_train[idx][0],
            "허리:", X_train[idx][1],
            "분류:", classes[y_train[idx]],
            "거리:", round(dist, 2)
    )
