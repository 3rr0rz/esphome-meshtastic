import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import sensor
from esphome.const import CONF_TYPE

from . import CONF_MESHTASTIC_ID, Meshtastic, meshtastic_ns

DEPENDENCIES = ["meshtastic"]

LocalMetricSensor = meshtastic_ns.class_(
    "LocalMetricSensor", sensor.Sensor, cg.PollingComponent, cg.Parented.template(Meshtastic)
)
LocalMetric = meshtastic_ns.enum("LocalMetric", is_class=True)
METRICS = {
    "channel_utilization": (LocalMetric.CHANNEL_UTILIZATION, "%", 1),
    "air_util_tx": (LocalMetric.AIR_UTIL_TX, "%", 1),
    "known_nodes": (LocalMetric.KNOWN_NODES, "", 0),
}


def metric_defaults(config):
    _, unit, decimals = METRICS[config[CONF_TYPE]]
    config.setdefault("unit_of_measurement", unit)
    config.setdefault("accuracy_decimals", decimals)
    config.setdefault("state_class", "measurement")
    config.setdefault("entity_category", "diagnostic")
    return config


CONFIG_SCHEMA = cv.All(
    sensor.sensor_schema(LocalMetricSensor)
    .extend(cv.polling_component_schema("60s"))
    .extend(
        {
            cv.GenerateID(CONF_MESHTASTIC_ID): cv.use_id(Meshtastic),
            cv.Required(CONF_TYPE): cv.one_of(*METRICS, lower=True),
        }
    ),
    metric_defaults,
)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_MESHTASTIC_ID])
    var = cg.new_Pvariable(config["id"])
    await cg.register_component(var, config)
    await sensor.register_sensor(var, config)
    cg.add(var.set_parent(parent))
    cg.add(var.set_metric(METRICS[config[CONF_TYPE]][0]))
