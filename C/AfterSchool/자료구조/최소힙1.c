#include <stdio.h>

#define CAPACITY 100

int heap[CAPACITY]={0};
int size = 0;

void insert(int value){
    // 힙이 가득 찼는지 예외 처리
    if (size >= CAPACITY) {
        return;
    }

    int index = size;
    heap[index] = value;
    size++;

    // 루트(0)에 도달하거나, 부모 노드가 현재 노드보다 크거나 같을 때까지 반복
    while (index > 0) {
        int parent = (index - 1) / 2; // 0-based 인덱스에서의 부모 노드 위치

        // 부모보다 자식이 더 크면 위치 교환 (최소 힙을 원하면 부등호를 < 로 변경)
        if (heap[parent] < heap[index]) {
            int temp = heap[parent];
            heap[parent] = heap[index];
            heap[index] = temp;

            index = parent; // 현재 위치를 부모 위치로 갱신
        } else {
            break; // 힙 조건을 만족하면 종료
        }
    }

    return;
}
int removeMin(void) {
    // 힙이 비어 있으면 -1 반환 (문제 조건)
    if (size == 0) {
        return -1;
    }

    // 루트(0번 인덱스)에 항상 가장 작은 값이 들어있음
    int min = heap[0];

    // 맨 마지막 값을 루트(0번)로 옮기고 크기 1 감소
    size--;
    heap[0] = heap[size];

    // 루트로 온 값을 자식들과 비교하며 아래로 내림 (Down-Heap)
    int index = 0;
    while (index * 2 + 1 < size){
        int left = index * 2 + 1;
        int right = index * 2 + 2;
        int smallest = index; // 나, 왼쪽 자식, 오른쪽 자식 중 가장 작은 위치 찾기

        // 왼쪽 자식이 더 작으면 smallest 갱신
        if (left < size && heap[left] < heap[smallest]) {
            smallest = left;
        }
        // 오른쪽 자식이 존재하고, 현재 smallest보다 더 작으면 갱신
        if (right < size && heap[right] < heap[smallest]) {
            smallest = right;
        }

        // 자식 중 나보다 작은 애가 있으면 자리 교환
        if (smallest != index) {
            int temp = heap[index];
            heap[index] = heap[smallest];
            heap[smallest] = temp;

            index = smallest; // 내려간 위치에서 다시 비교하기 위해 인덱스 갱신
        } else {
            break; // 내가 두 자식보다 작거나 같으면 정렬 완료!
        }
    }

    return min;
}
int main(void){
    int m;
    scanf("%d",&m);
    for (int i=0;i<m;i++){
        int n;
        scanf("%d",&n);
        if (n==1){
            int vv;
            scanf("%d",&vv);
            insert(vv);
        }
        else if (n==2){
            int result;
            result = removeMin();
            if(result == -1){
                printf("EMPTY");
                continue;
            }
            printf("%d",result);

        }
    }

    return 0;
}