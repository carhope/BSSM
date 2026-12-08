#include <stdio.h>
void swap(int *a, int *b){
    int  temp;
    temp = *a;
    *a = *b;
    *b = temp;
}
int partition(int Arr[], int low, int high){
    int pivot = Arr[high];
    int i = low-1;
    for (int j=low;j<high;j++){
        if (Arr[j]<= pivot){
            i += 1;
            swap(&Arr[i],&Arr[j]);
        }
    }
    swap(&Arr[i+1],&Arr[high]);
    return i +1;

}

void quickSort(int Arr[], int low,int high){
    if (low >= high){
        return;
    }

    int p = partition(Arr,low,high);

    quickSort(Arr,low,p-1);
    quickSort(Arr,p+1,high);
}

int main(){
    int n;
    scanf("%d",&n);
    int arr[n];
    int low = 0;
    int high = n-1;


    for (int k=0;k<n;k++){
        scanf("%d",&arr[k]);
    }
    quickSort(arr,low,high);

    for (int h = 0;h<n;h++){
        printf("%d ",arr[h]);
    }
}