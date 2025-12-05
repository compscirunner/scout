#include <stdio.h>

#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>
#include <std_msgs/msg/int32.h>
#include <std_srvs/srv/trigger.h>
#include <rmw_microros/rmw_microros.h>

#include "pico/stdlib.h"
#include "pico/bootrom.h"
#include "pico_uart_transports.h"

const uint LED_PIN = 25;
const uint LEFT_HEADLIGHT = 0;   // GP0
const uint RIGHT_HEADLIGHT = 1;  // GP1

// Mode: 0=off, 1=left, 2=right, 3=alternate
int headlight_mode = 0;
bool toggle_state = false;

rcl_subscription_t subscriber;
std_msgs__msg__Int32 recv_msg;

rcl_service_t reboot_service;
std_srvs__srv__Trigger_Request reboot_req;
std_srvs__srv__Trigger_Response reboot_res;

void subscription_callback(const void *msgin)
{
    const std_msgs__msg__Int32 *msg = (const std_msgs__msg__Int32 *)msgin;
    headlight_mode = msg->data;
}

void reboot_service_callback(const void *req, void *res)
{
    std_srvs__srv__Trigger_Response *response = (std_srvs__srv__Trigger_Response *)res;

    // Set response
    response->success = true;
    snprintf(response->message.data, response->message.capacity,
             "Rebooting to BOOTSEL mode...");
    response->message.size = strlen(response->message.data);

    // Small delay to send response
    sleep_ms(100);

    // Reboot into BOOTSEL mode
    reset_usb_boot(0, 0);
}

void timer_callback(rcl_timer_t *timer, int64_t last_call_time)
{
    switch(headlight_mode) {
        case 0:  // Both off
            gpio_put(LEFT_HEADLIGHT, 1);
            gpio_put(RIGHT_HEADLIGHT, 1);
            break;
        case 1:  // Left on
            gpio_put(LEFT_HEADLIGHT, 0);
            gpio_put(RIGHT_HEADLIGHT, 1);
            break;
        case 2:  // Right on
            gpio_put(LEFT_HEADLIGHT, 1);
            gpio_put(RIGHT_HEADLIGHT, 0);
            break;
        case 3:  // Alternate
            toggle_state = !toggle_state;
            gpio_put(LEFT_HEADLIGHT, !toggle_state);
            gpio_put(RIGHT_HEADLIGHT, toggle_state);
            break;
    }
}

int main()
{
    rmw_uros_set_custom_transport(
		true,
		NULL,
		pico_serial_transport_open,
		pico_serial_transport_close,
		pico_serial_transport_write,
		pico_serial_transport_read
	);

    // Initialize onboard LED
    gpio_init(LED_PIN);
    gpio_set_dir(LED_PIN, GPIO_OUT);
    
    // Initialize headlights
    gpio_init(LEFT_HEADLIGHT);
    gpio_set_dir(LEFT_HEADLIGHT, GPIO_OUT);
    gpio_init(RIGHT_HEADLIGHT);
    gpio_set_dir(RIGHT_HEADLIGHT, GPIO_OUT);

    rcl_timer_t timer;
    rcl_node_t node;
    rcl_allocator_t allocator;
    rclc_support_t support;
    rclc_executor_t executor;

    allocator = rcl_get_default_allocator();

    // Wait for agent successful ping for 2 minutes.
    const int timeout_ms = 1000; 
    const uint8_t attempts = 120;

    rcl_ret_t ret = rmw_uros_ping_agent(timeout_ms, attempts);

    if (ret != RCL_RET_OK)
    {
        // Unreachable agent, exiting program.
        return ret;
    }

    rclc_support_init(&support, 0, NULL, &allocator);

    rclc_node_init_default(&node, "pico_node", "", &support);
    
    // Create subscriber for headlight commands
    rclc_subscription_init_default(
        &subscriber,
        &node,
        ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Int32),
        "headlight_cmd");

    // Create service for rebooting to BOOTSEL mode
    rclc_service_init_default(
        &reboot_service,
        &node,
        ROSIDL_GET_SRV_TYPE_SUPPORT(std_srvs, srv, Trigger),
        "/pico/reboot_bootsel");

    // Timer for updating LEDs
    rclc_timer_init_default(
        &timer,
        &support,
        RCL_MS_TO_NS(500),
        timer_callback);

    // Executor with 3 handles: subscription + timer + service
    rclc_executor_init(&executor, &support.context, 3, &allocator);
    rclc_executor_add_subscription(&executor, &subscriber, &recv_msg, &subscription_callback, ON_NEW_DATA);
    rclc_executor_add_timer(&executor, &timer);
    rclc_executor_add_service(&executor, &reboot_service, &reboot_req, &reboot_res, reboot_service_callback);

    gpio_put(LED_PIN, 1);

    while (true)
    {
        rclc_executor_spin_some(&executor, RCL_MS_TO_NS(100));
    }
    return 0;
}
