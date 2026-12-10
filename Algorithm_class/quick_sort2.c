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
    int k;
    scanf("%d",&n);
    scanf("%d",&k);

    if(k>n){
        return 0;
    }
    int arr[n];
    int low = 0;
    int high = n-1;


    for (int o=0;o<n;o++){
        scanf("%d",&arr[o]);
    }
    quickSort(arr,low,high);

    for (int o=n-1;o>0;o--){
        printf("%d ",arr[o]);
    }
    printf("\n");
    for (int h = n-1;h>k;h--){
        printf("%d ",arr[h]);
    }
}