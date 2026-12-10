#include <stdio.h>
#define MAX 100
int temp[MAX];

void merge(int A[],int left, int mid, int right);
void mergeSort(int A[],int left, int right);



int main(){
    int A[] = {8,3,2,9,7,1,5,4};
    int n=sizeof(A)/sizeof(A[0]);
    printf("정렬전");
    for (int i=0;i<n;i++){
        printf("%d ",A[i]);
    }
    printf("\n");
    mergeSort(A,0,n-1);
    printf("정렬후");
    for (int o=0;o<n;o++){
        printf("%d ",A[o]);
    }
}