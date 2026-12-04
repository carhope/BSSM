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

int main(void){
    int n;
    scanf("%d",&n);
    scanf("%d",&heap[CAPACITY]);
    for (int i=1;i<n;i++){
        int value;
        scanf("%d",&value);
        insert(value);
    }
    for (int i=0;i<size;i++){
        if(i>0){
            printf(" ");
        }
        printf("%d",heap[i]);
    }

    printf("\n%d\n",heap[0]);
    return 0;
}