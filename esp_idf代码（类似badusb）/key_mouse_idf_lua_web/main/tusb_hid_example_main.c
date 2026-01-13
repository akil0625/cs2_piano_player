#include <stdlib.h>
#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_wifi.h"
#include "esp_event.h"
#include "esp_netif.h"
#include "esp_log.h"
#include "esp_http_server.h"
#include "nvs_flash.h"

#include "mylua.h"
#include "mouse_and_keyboard.h"

#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"

#include "mdns.h"

static const char *TAG = "APP";
lua_State *L;
static bool wifi_connected = false;

// ✅ Wi-Fi 事件处理器
static void wifi_event_handler(void *arg, esp_event_base_t event_base,
                               int32_t event_id, void *event_data) {
    if (event_base == WIFI_EVENT && event_id == WIFI_EVENT_STA_START) {
        esp_wifi_connect();
    } else if (event_base == WIFI_EVENT && event_id == WIFI_EVENT_STA_DISCONNECTED) {
        ESP_LOGW(TAG, "Disconnected, retrying...");
        esp_wifi_connect();
    } else if (event_base == IP_EVENT && event_id == IP_EVENT_STA_GOT_IP) {
        ip_event_got_ip_t *event = (ip_event_got_ip_t *)event_data;
        ESP_LOGI(TAG, "Got IP: " IPSTR, IP2STR(&event->ip_info.ip));
        wifi_connected = true;
    }
}

// ✅ Wi-Fi 初始化
void wifi_init_sta(void) {
    esp_netif_init();
    esp_event_loop_create_default();
    esp_netif_create_default_wifi_sta();

    esp_event_handler_register(WIFI_EVENT, ESP_EVENT_ANY_ID, &wifi_event_handler, NULL);
    esp_event_handler_register(IP_EVENT, IP_EVENT_STA_GOT_IP, &wifi_event_handler, NULL);

    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    esp_wifi_init(&cfg);

    wifi_config_t wifi_config = {
        .sta = {
            .ssid = "OpenWrt",
            .password = "12345678",
        },
    };

    esp_wifi_set_mode(WIFI_MODE_STA);
    esp_wifi_set_config(WIFI_IF_STA, &wifi_config);
    esp_wifi_start();

    ESP_LOGI(TAG, "Wi-Fi started, connecting to %s...", wifi_config.sta.ssid);
}
char *buf = NULL;
// ✅ HTTP 处理函数：接收 Lua 脚本并执行
esp_err_t lua_post_handler(httpd_req_t *req) {
    size_t content_len = req->content_len;
    if (content_len > 128 * 1024) { 
        httpd_resp_send(req, "Script too large", HTTPD_RESP_USE_STRLEN);
        return ESP_FAIL;
    }
    
    
    if (!buf) {
        httpd_resp_send(req, "Memory allocation failed", HTTPD_RESP_USE_STRLEN);
        return ESP_FAIL;
    }
    ESP_LOGI(TAG, "ContentLen : %d", content_len);
    int remaining = content_len;
    int received = 0;
    int total_received = 0;
    while(remaining > 0) {
        received = httpd_req_recv(req, buf+total_received, remaining);
        remaining -= received;
        total_received += received;
        if (received <= 0) {
            httpd_resp_send(req, "Receive failed", HTTPD_RESP_USE_STRLEN);
            return ESP_FAIL;
        }
    }

    


    buf[content_len] = '\0';
    
    ESP_LOGI(TAG, "Executing Lua script (%d bytes)", total_received);
    if (luaL_dostring(L, buf) != LUA_OK) {
        const char *err = lua_tostring(L, -1);
        ESP_LOGE(TAG, "Lua error: %s", err);
        httpd_resp_send(req, err, HTTPD_RESP_USE_STRLEN);
        lua_pop(L, 1);
    } else {
        httpd_resp_send(req, "OK", HTTPD_RESP_USE_STRLEN);
    }
    
    return ESP_OK;
}

// ✅ 启动 HTTP 服务器
void start_web_server(void) {
    httpd_config_t config = HTTPD_DEFAULT_CONFIG();
    httpd_handle_t server = NULL;
    if (httpd_start(&server, &config) == ESP_OK) {
        httpd_uri_t lua_post = {
            .uri = "/run",
            .method = HTTP_POST,
            .handler = lua_post_handler,
            .user_ctx = NULL
        };
        httpd_register_uri_handler(server, &lua_post);
        ESP_LOGI(TAG, "HTTP server started");
    } else {
        ESP_LOGE(TAG, "Failed to start HTTP server");
    }
}

// ✅ 主程序入口
void app_main(void)
{
    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        nvs_flash_erase();
        nvs_flash_init();
    }

    wifi_init_sta();   // 连接 Wi-Fi
    init_USB();        // 初始化 HID
    
    init_lua(&L);      // 注册 HID 函数和宏
    buf = malloc(128 *1024);
    // 等待 Wi-Fi 连接成功
    while (!wifi_connected) {
        vTaskDelay(pdMS_TO_TICKS(100));
    }

    start_web_server(); // 启动网页服务

    // 初始化 mDNS 服务
    esp_err_t err = mdns_init();
    if (err) {
        printf("MDNS Init failed: %d\n", err);
        return;
    }

    // 设置 hostname
    mdns_hostname_set("remote-hid");
    
    // ✅ 添加HTTP服务到mDNS（重要！）
    mdns_service_add(NULL, "_http", "_tcp", 80, NULL, 0);

    // 可选：添加TXT记录提供更多信息
    mdns_txt_item_t txt_records[] = {
        {"device", "remote-hid"},
        {"version", "1.0"},
        {"protocol", "HTTP"}
    };
    mdns_service_txt_set("_http", "_tcp", txt_records, 3);

    // 可选：设置实例名称
    mdns_instance_name_set("Remote HID Controller");
}
