#include <stdio.h>
#include <string.h>

#define MAX_SIZE 100

// 학생의 화장실 요청 정보를 담는 구조체
typedef struct work {
    char name[50];   // 학생 이름
    int urgency;     // 급한 정도 (클수록 더 급함)
    int wait_time;   // 기다린 시간 (분 단위, 클수록 오래 기다림)
} work;

// 최대 힙 기반 우선순위 큐 구조체 (인덱스 1부터 사용)
typedef struct {
    work heap[MAX_SIZE];
    int size;
} PriorityQueue;

// 우선순위 큐 초기화
void initQueue(PriorityQueue *pq) {
    pq->size = 0;
}

// 큐가 비어있는지 확인
int isEmpty(PriorityQueue *pq) {
    return pq->size == 0;
}

// 두 학생 데이터 교환
void swap(work *a, work *b) {
    work temp = *a;
    *a = *b;
    *b = temp;
}

// a가 b보다 우선순위가 높으면 1, 아니면 0 반환
int isHigherPriority(work a, work b) {
    // 1순위: 급한 정도 비교 (큰 값 우선)
    if (a.urgency != b.urgency) {
        return a.urgency > b.urgency;
    }
    // 2순위: 기다린 시간 비교 (큰 값 우선)
    if (a.wait_time != b.wait_time) {
        return a.wait_time > b.wait_time;
    }
    // 3순위: 이름 비교 (사전순/가나다순 앞선 이름 우선)
    return strcmp(a.name, b.name) < 0;
}

// 우선순위 큐에 학생 요청 삽입 (Push)
int push(PriorityQueue *pq, work item) {
    if (pq->size >= MAX_SIZE - 1) {
        printf("대기열이 가득 찼습니다.\n");
        return 0;
    }

    int idx = ++(pq->size);
    pq->heap[idx] = item;

    // 부모 노드와 비교하며 위로 이동 (Heapify Up)
    while (idx > 1 && isHigherPriority(pq->heap[idx], pq->heap[idx / 2])) {
        swap(&pq->heap[idx], &pq->heap[idx / 2]);
        idx /= 2;
    }
    return 1;
}

// 가장 우선순위가 높은 학생 요청 꺼내기 (Pop)
int pop(PriorityQueue *pq, work *out) {
    if (isEmpty(pq)) {
        printf("대기 중인 학생이 없습니다.\n");
        return 0;
    }

    *out = pq->heap[1];
    pq->heap[1] = pq->heap[(pq->size)--];

    // 자식 노드들과 비교하며 아래로 이동 (Heapify Down)
    int idx = 1;
    while (idx * 2 <= pq->size) {
        int left = idx * 2;
        int right = idx * 2 + 1;
        int best = left;

        // 오른쪽 자식이 존재하고 왼쪽 자식보다 우선순위가 높으면 선택
        if (right <= pq->size && isHigherPriority(pq->heap[right], pq->heap[left])) {
            best = right;
        }

        // 현재 노드가 더 우선순위가 높으면 정렬 완료
        if (isHigherPriority(pq->heap[idx], pq->heap[best])) {
            break;
        }

        swap(&pq->heap[idx], &pq->heap[best]);
        idx = best;
    }
    return 1;
}

int main(void) {
    PriorityQueue pq;
    initQueue(&pq);

    // 테스트용 학생 데이터 (동률 조건 포함)
    work students[] = {
        {"김철수", 5, 3},
        {"이영희", 8, 1},  // 급한 정도가 가장 높음 -> 1순위
        {"박민수", 5, 7},  // 급한 정도(5) 동률 중 기다린 시간(7)이 가장 김 -> 2순위
        {"강지훈", 5, 3}   // 급한 정도(5), 기다린 시간(3) 동률 중 '강지훈'이 '김철수'보다 사전순 앞섬 -> 3순위
    };

    int count = sizeof(students) / sizeof(students[0]);
    for (int i = 0; i < count; i++) {
        push(&pq, students[i]);
    }

    printf("=== 화장실 보내주는 순서 ===\n");
    int order = 1;
    work current;
    while (!isEmpty(&pq)) {
        pop(&pq, &current);
        printf("%d번째: %s (급함: %d, 기다린 시간: %d분)\n",
               order++, current.name, current.urgency, current.wait_time);
    }

    return 0;
}