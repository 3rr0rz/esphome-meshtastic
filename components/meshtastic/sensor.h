#pragma once

#include "esphome/core/defines.h"
#ifdef USE_SENSOR
#include <cmath>
#include "esphome/components/sensor/sensor.h"
#include "esphome/core/component.h"
#include "meshtastic.h"

namespace esphome {
namespace meshtastic {

enum class LocalMetric : uint8_t { CHANNEL_UTILIZATION, AIR_UTIL_TX, KNOWN_NODES };

class LocalMetricSensor : public sensor::Sensor, public PollingComponent, public Parented<Meshtastic> {
 public:
  void set_metric(LocalMetric metric) { this->metric_ = metric; }

  void update() override {
    switch (this->metric_) {
      case LocalMetric::CHANNEL_UTILIZATION:
        this->publish_state(this->parent_->has_radio_metrics() ? this->parent_->get_channel_utilization() : NAN);
        break;
      case LocalMetric::AIR_UTIL_TX:
        this->publish_state(this->parent_->has_radio_metrics() ? this->parent_->get_air_util_tx() : NAN);
        break;
      case LocalMetric::KNOWN_NODES:
        this->publish_state(this->parent_->get_known_node_count());
        break;
    }
  }

 protected:
  LocalMetric metric_{LocalMetric::KNOWN_NODES};
};

}  // namespace meshtastic
}  // namespace esphome
#endif
