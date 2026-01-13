idf_component_register(
    SRCS "tusb_hid_example_main.c" "mouse_and_keyboard.c" "mylua.c" "piano.c"
    INCLUDE_DIRS "."
    PRIV_REQUIRES   esp_driver_gpio
                    esp_wifi
                    esp_event
                    esp_netif 
                    esp_http_server
                    esp_tinyusb
                    lua
                    nvs_flash
                    driver
                    esp_timer
    )
