import can
import argparse

def get_blf_signal_ids(blf_path):
    blf_data = can.io.blf.BLFReader(blf_path)

    unique_signals_id = []

    for message in blf_data:
        if message.arbitration_id not in unique_signals_id:
            unique_signals_id.append(message.arbitration_id)

    return unique_signals_id


def extract_messages_with_arbitration_ids(dbc_file, arbitration_ids):
    # message_names = []
    dbc_lines = []
    unique_dbc_ids = []
    with open(dbc_file, 'r') as f:
        lines = f.readlines()
        for line in lines:
            if line.startswith("BO_"):
                parts = line.split()
                current_message_id = int(parts[1])
                if current_message_id not in unique_dbc_ids:
                    unique_dbc_ids.append(current_message_id)
                if current_message_id in arbitration_ids:
                    # message_names.append(parts[2])
                    dbc_lines.append(line)

    return dbc_lines


if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Process BLF and DBC signals.')

    parser.add_argument("blf_path", help="target_blf_file")
    parser.add_argument("dbc_path", help="target_dbc_file")

    args = parser.parse_args()

    unique_ids = get_blf_signal_ids(args.blf_path)

    dbc_messages = extract_messages_with_arbitration_ids(args.dbc_path, unique_ids)

    for dbc_message in dbc_messages:
        # Removing last character as it is \n.
        print(dbc_message[:-1])
