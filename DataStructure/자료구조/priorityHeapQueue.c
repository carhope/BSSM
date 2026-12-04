#include <stdio.h>
#define CAPACITY 100
typedef struct Task{
    int id;
    int priority;
    int order;
}Task;
Task heap[CAPACITY];
int heapSize =0;
int nextOrder;


int comefirst(Task a, Task b){
    if (a.priority != b.priority){
        return a.priority < b.priority;
    }
    return a.order < b.order;
}

Task removeMin(){
    Task first = heap[0];
    heapSize--;

    if (heapSize==0){
        return first;
    }

    heap[0] = heap[heapSize];
    int index = 0;

    while (1){
        int left = index*2 +1;
        int right = index * 2 +2;
        if(left>=heapSize){
            break;
        }
        int child = left;
        if(right < heapSize && comefirst(heap[right],heap[left])){
            child = right;
        }
        if(!comefirst(heap[child],heap[index])){
            break;
        }
        Task temp = heap[index];
        heap[index] = heap[child];
        heap[child] = temp;
        index = child;
    }
    return first;
}



void insert(Task t){
    int index = heapSize;
    heap[index] = t;
    heapSize++;

    while (index>0){
        int parent = (index-1)/2;

        if (!comefirst(heap[parent],heap[index])){
            Task temp = heap[index];
            heap[index] = heap[parent];
            heap[parent]= temp;
            index = parent;
        }
        else{
            break;
        }

    }
}

int main(){
    int n;
    scanf("%d",&n);

    for (int i=0;i<n;i++){
        int command;
        scanf("%d",&command);
        if (command==1){
            Task task;
            scanf("%d %d",&task.id,&task.priority);

            task.order = nextOrder;
            nextOrder++;
            insert(task);
        }
        else if(command==2){
            if(heapSize==0){
                printf("비었다");
            }
            else{
                Task task = removeMin();
            }
        }
    }
    return 0;
}