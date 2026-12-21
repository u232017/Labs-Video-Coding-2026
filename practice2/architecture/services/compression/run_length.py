def Runlenght_encode(array):
    if len(array) == 0:
        return []

    encoded = []
    current_val = array[0]
    count = 1

    for val in array[1:]:
        if val == current_val:
            count += 1
        else:
            encoded.append((count, current_val))
            current_val = val
            count = 1

    encoded.append((count, current_val))
    return encoded


def Runlenght_decode(array_decoded):
    decoded = []
    for count, val in array_decoded:
        decoded.extend([val] * count)
    return decoded
