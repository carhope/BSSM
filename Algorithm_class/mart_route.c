#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { ZONE_COUNT = 6 };

typedef struct {
    const char *name;
    int zone;
} Product;

typedef struct {
    int to;
    int seconds;
} Edge;

static const char *const zones[ZONE_COUNT] = {
    "입구", "채소 코너", "간식", "정육", "유제품", "장난감"
};

static const Product products[] = {
    {"당근", 1}, {"양파", 1},
    {"감자칩", 2}, {"초콜릿", 2},
    {"삼겹살", 3}, {"닭고기", 3},
    {"우유", 4}, {"치즈", 4},
    {"인형", 5}, {"장난감 자동차", 5}
};

/* 각 행은 해당 구역의 인접 리스트다. -1은 목록의 끝이다.
   양방향 통로이므로 같은 연결을 양쪽 구역에 기록한다. */
static const Edge graph[ZONE_COUNT][ZONE_COUNT] = {
    {{1, 6}, {3, 7}, {5, 6}, {-1, 0}},           /* 입구 */
    {{0, 6}, {2, 2}, {5, 4}, {-1, 0}},           /* 채소 코너 */
    {{1, 2}, {3, 11}, {4, 6}, {5, 5}, {-1, 0}},  /* 간식 */
    {{0, 7}, {2, 11}, {4, 2}, {-1, 0}},          /* 정육 */
    {{2, 6}, {3, 2}, {5, 4}, {-1, 0}},           /* 유제품 */
    {{0, 6}, {1, 4}, {2, 5}, {4, 4}, {-1, 0}}    /* 장난감 */
};

static int find_product(const char *name)
{
    for (size_t i = 0; i < sizeof products / sizeof products[0]; ++i) {
        if (strcmp(products[i].name, name) == 0) {
            return products[i].zone;
        }
    }
    return -1;
}

static void dijkstra(int start, int distance[], int previous[])
{
    int visited[ZONE_COUNT] = {0};

    for (int zone = 0; zone < ZONE_COUNT; ++zone) {
        distance[zone] = INT_MAX;
        previous[zone] = -1;
    }
    distance[start] = 0;

    for (int step = 0; step < ZONE_COUNT; ++step) {
        int current = -1;
        int best = INT_MAX;

        /* 아직 방문하지 않은 구역 중 시간이 가장 짧은 곳을 고른다. */
        for (int zone = 0; zone < ZONE_COUNT; ++zone) {
            if (!visited[zone] && distance[zone] < best) {
                best = distance[zone];
                current = zone;
            }
        }
        if (current == -1) {
            break;
        }
        visited[current] = 1;

        for (int i = 0; graph[current][i].to != -1; ++i) {
            Edge edge = graph[current][i];
            int next_time = distance[current] + edge.seconds;

            if (!visited[edge.to] && next_time < distance[edge.to]) {
                distance[edge.to] = next_time;
                previous[edge.to] = current;
            }
        }
    }
}

static void print_route(int start, int destination, const int previous[])
{
    int route[ZONE_COUNT];
    int count = 0;

    /* 목적지부터 출발지까지 거슬러 올라간 다음 역순으로 출력한다. */
    for (int zone = destination; zone != start; zone = previous[zone]) {
        route[count++] = zone;
    }
    printf("최단 경로: %d번 %s", start, zones[start]);
    while (count > 0) {
        int zone = route[--count];
        printf(" -> %d번 %s", zone, zones[zone]);
    }
    putchar('\n');
}

int main(void)
{
    char product_name[128];
    char position[64];
    char *end;
    int distance[ZONE_COUNT];
    int previous[ZONE_COUNT];

    puts("마트 상품 검색 및 최단 경로 안내");
    for (int zone = 0; zone < ZONE_COUNT; ++zone) {
        printf("%d번 %s\n", zone, zones[zone]);
    }
    puts("\n등록된 상품");

    for (size_t i = 0; i < sizeof products / sizeof products[0]; ++i) {
        printf("- %s\n", products[i].name);
    }
    
    putchar('\n');
    printf("찾을 상품명: ");
    if (fgets(product_name, sizeof product_name, stdin) == NULL) {
        puts("상품명을 입력해 주세요.");
        return 1;
    }
    size_t line_end = strcspn(product_name, "\r\n");
    if (product_name[line_end] == '\0') {
        puts("상품명을 한 줄로 입력해 주세요.");
        return 1;
    }
    product_name[line_end] = '\0';

    printf("현재 위치 번호 (0~5): ");
    if (fgets(position, sizeof position, stdin) == NULL) {
        puts("현재 위치를 입력해 주세요.");
        return 1;
    }

    long start = strtol(position, &end, 10);
    if (end == position || start < 0 || start >= ZONE_COUNT ||
        end[strspn(end, " \t\r\n")] != '\0' ||
        (strchr(position, '\n') == NULL && !feof(stdin))) {
        puts("현재 위치는 0~5 사이의 정수로 입력해 주세요.");
        return 1;
    }

    int destination = find_product(product_name);
    if (destination == -1) {
        puts("등록된 상품 목록에서 찾을 수 없습니다.");
        return 0;
    }

    dijkstra((int)start, distance, previous);
    printf("상품 위치: %d번 %s\n", destination, zones[destination]);
    if (distance[destination] == INT_MAX) {
        puts("이동할 수 있는 경로가 없습니다.");
        return 0;
    }

    printf("최단 이동 시간: %d초\n", distance[destination]);
    if (start != destination) {
        print_route((int)start, destination, previous);
    }
    return 0;
}
