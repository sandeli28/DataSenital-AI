from simulator.generators import generate_payload_pair


def create_transfer(seed: int, scenario: str, record_count: int = 100):
    return generate_payload_pair(seed, scenario, record_count)
