import subprocess


def getInitCommand(graphFile, numSteps, numWalks, innateOpinionsFile, queries=None):
    command = ["./oracle", graphFile, str(numSteps), str(numWalks), innateOpinionsFile]
    if queries is not None:
        command.extend(["--rwQueries", str(queries)])
    return command

def estimateOpinionsOfGivenVertices(verticesToClassify, graphFile=None, numSteps=None, numWalks=None, innateOpinionsFile=None, command=None):
    uniqueVerticesToClassify = set(verticesToClassify)
    vertexFile = "vertices.txt"
    with open(vertexFile, "w") as f:
        for v in uniqueVerticesToClassify:
            f.write(f"{v}\n")

    if command is None:
        command = getInitCommand(graphFile, numSteps, numWalks, innateOpinionsFile)
    command.extend(["--verticesFile", vertexFile])

    return estimateOpinionsWithCommand(command)

def estimateOpinionsWithCommand(command):
    import subprocess
    result = subprocess.run(command, capture_output=True, text=True)
    output_lines = result.stdout.strip().split("\n")

    opinions = {}
    time_taken = float(output_lines[0]) if output_lines else 0.0

    for line in output_lines[1:]:
        parts = line.split()
        if len(parts) == 2:
            vertex, opinion = int(parts[0]), float(parts[1])
            opinions[vertex] = opinion

    return opinions, time_taken
