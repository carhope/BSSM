from sklearn import datasets

iris = datasets.load_iris()
print(iris.data.shape)   # 데이터의 크기 확인
print(iris.data[:3])     # 앞의 3송이만 출력(슬라이싱)
print(iris.feature_names)
print(iris.target_names)
print(iris.target)

import matplotlib.pyplot as plt

x_index = 0   # 가로축: 꽃받침 길이
y_index = 1   # 세로축: 꽃받침 너비

formatter = plt.FuncFormatter(lambda i, *args: iris.target_names[int(i)])

plt.figure(figsize=(5, 4))
plt.scatter(iris.data[:, x_index], iris.data[:, y_index], c=iris.target)
plt.colorbar(ticks=[0, 1, 2], format=formatter)
plt.xlabel(iris.feature_names[x_index])
plt.ylabel(iris.feature_names[y_index])
plt.tight_layout()
plt.show()

from sklearn.model_selection import train_test_split

X = iris.data      # 특징 (입력)
y = iris.target    # 정답 (레이블)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=4) # 학습데이터80:테스트데이터20

print(X_train.shape, X_test.shape)

from sklearn.neighbors import KNeighborsClassifier

knn = KNeighborsClassifier(n_neighbors=5)   # k = 5
knn.fit(X_train, y_train)                   # 훈련

from sklearn import metrics

y_pred = knn.predict(X_test)                       # 시험 문제 풀기
scores = metrics.accuracy_score(y_test, y_pred)    # 채점
print(scores)

k_range = range(1, 26)
scores = []

for k in k_range:
    knn = KNeighborsClassifier(n_neighbors=k)
    knn.fit(X_train, y_train)
    y_pred = knn.predict(X_test)
    scores.append(metrics.accuracy_score(y_test, y_pred))

plt.plot(k_range, scores)
plt.xlabel('k')
plt.ylabel('accuracy')
plt.show()

knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(X, y)                       # 전체 데이터로 훈련

classes = {0: 'setosa', 1: 'versicolor', 2: 'virginica'}

x_new = [[3, 4, 5, 2],
         [5, 4, 2, 2]]              # 꽃 2송이 (특징 4개씩)

y_predict = knn.predict(x_new)

print(classes[y_predict[0]])
print(classes[y_predict[1]])

from sklearn import datasets, metrics
import matplotlib.pyplot as plt

digits = datasets.load_digits()
print(digits.images.shape)
print(digits.target[:10])

plt.imshow(digits.images[0], cmap=plt.cm.gray_r, interpolation='nearest')
plt.show()

n_samples = len(digits.images)
data = digits.images.reshape((n_samples, -1))
print(data.shape)

from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

X_train, X_test, y_train, y_test = train_test_split(
    data, digits.target, test_size=0.2, random_state=4)

knn = KNeighborsClassifier(n_neighbors=6)
knn.fit(X_train, y_train)

y_pred = knn.predict(X_test)
print(metrics.accuracy_score(y_test, y_pred))

print(y_test[10])                    # 진짜 정답
print(knn.predict([X_test[10]]))     # 모델의 예측

plt.imshow(X_test[10].reshape(8, 8), cmap=plt.cm.gray_r, interpolation='nearest')
plt.show()

from sklearn.metrics import ConfusionMatrixDisplay

ConfusionMatrixDisplay.from_estimator(knn, X_test, y_test)
plt.show()