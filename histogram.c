#include<stdio.h>

int main(){
    int nc = 0;
    char c;
    int ncs[62];

    for (int m = 0; m < 62; m++){
        ncs[m] = 0;
    }

    //info only a-z A-Z 0-9
    printf("only a-z A-Z 0-9\n");

    // horizontal bar
    while((c=getchar()) != '\n'){
        if (nc==0){
            printf("\033[1mhorizontal bar\033[0m\n");
        }
        // printf("█");
        if(c>='0'&&c<='9'){
            ncs[c - '0']++;
        } else if (c >= 'A' && c <= 'Z'){
            ncs[c - 'A' + 10]++;
        } else {
            ncs[c - 'a' + 10 + 26]++;
        }
        ++nc;
    }
    // printf("%d\n",nc);
    int no_zero_charactors_number = 0;
    for (int i = 0; i < 62; i++){
        if(ncs[i] != 0) {
            no_zero_charactors_number++;
            if(i<=9){
                printf("%c ",(char)(i+'0'));
                
            } else if(i<36){
                printf("%c ",(char)(i+'A'-10));
            } else {
                printf("%c ",(char)(i+'a'-36));
            }
            for(int j = 0;j < ncs[i];j++){
                printf("█");
            }
            printf("%d\n",ncs[i]);
        }
    }
    printf("total: %d  categories: %d\n",nc,no_zero_charactors_number);


    //vertical bar
    printf("\033[1mvertical bar\033[0m\n");
    // while((c=getchar()) != '\n'){
    //     ++nc;
    // }
    // printf(" %d \n",nc);
    // for (int i = 0;i < nc; i++){
    //     printf("███\n");
    // }
    int max_char_number = 0;
    for (int i = 0;i < 62; i++){
        if (ncs[i] > max_char_number){
            max_char_number = ncs[i];
        }
    }


    for (int i = max_char_number + 1;i > 0;i--){
        for(int j = 0;j < 62; j++){
            if (ncs[j] != 0){
                if (i < ncs[j] + 1){
                    printf("███");
                } else if (i == ncs[j] + 1) {
                    printf(" %d ",ncs[j]);
                } else {
                    printf("   ");
                }
            }
            
        }
        printf("\n");
    }

    for (int i = 0; i < 62; i++){
        if(ncs[i] != 0) {
            if(i<=9){
                printf(" %c ",(char)(i+'0'));
            } else if(i<36){
                printf(" %c ",(char)(i+'A'-10));
            } else {
                printf(" %c ",(char)(i+'a'-36));
            }
        }
    }
    printf("\ntotal: %d  categories: %d",nc,no_zero_charactors_number);

    
}