def zigzag (matrix):
    rows = len(matrix)
    cols = len(matrix[0])
    output = []

    for s in range(rows + cols - 1):
        min_row = max(0, s - (cols - 1))
        max_row = min(rows - 1, s)

        if ((s % 2) == 0):
            for i in range(max_row, min_row - 1, -1):
                j = s - i
                output.append(matrix[i][j])
        else:
            for i in range(min_row, max_row + 1):
                j = s - i
                output.append(matrix[i][j])
    return output


def inverse_zigzag (values, rows=8, cols=8):
    if len(values) != rows * cols:
        raise ValueError("List length does not match matrix dimensions")

    matrix = [[0 for j in range(cols)] for i in range(rows)]

    n = 0
    for s in range(rows + cols - 1):

        min_row = max(0, s - (cols - 1))
        max_row = min(rows - 1, s)

        if ((s % 2) == 0):
            for i in range(max_row, min_row - 1, -1):
                j = s - i
                matrix[i][j] = values[n]
                n += 1
        else:
            for i in range(min_row, max_row + 1):
                j = s - i
                matrix[i][j] = values[n]
                n += 1
    return matrix
