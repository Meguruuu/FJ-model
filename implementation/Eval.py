import numpy as np
import os
import GraphReader
import Estimator
import OracleModule

numRepetitions = 1
experimentsOutputFolderPath = '../results/'

def runExperiments(datasets, opinionDistributions, option):
    numVertexSamples = [5000]

    parameters_rw = []
    if option == 1:
        t_values = [100, 1000, 5000, 10000]
        queries_values = [-1]
    if option == 2:
        t_values = [10000000000]
        queries_values = [5000, 10000, 20000, 40000, 80000]

    for t in t_values:
        for q in queries_values:
            parameters_rw.append({'t': t, 'method': 'rw', 'queries': q})

    parameters_power = []

    if option == 1:
        numSteps_values = [200, 400, 800]
        numWalks_values = [100, 500, 1000, 2000, 5000]
    if option == 2:
        numSteps_values = [800]
        numWalks_values = [100000000]

    for numSteps in numSteps_values:
        for numWalks in numWalks_values:
            for q in queries_values:
                parameters_power.append({
                    'method': 'power',
                    'numSteps': numSteps,
                    'numWalks': numWalks,
                    'queries': q
                })

    runExperimentsWithParameters(datasets, opinionDistributions, parameters_rw, numVertexSamples, 'givenS_rw')
    runExperimentsWithParameters(datasets, opinionDistributions, parameters_power, numVertexSamples, 'givenS_power')


def runExperimentsWithParameters(datasets, opinionDistributions, parameters, numVertexSamples, experimentType):
    for opinionDistribution in opinionDistributions:
        for dataset in datasets:
            print(f'Running for dataset {dataset} {opinionDistribution} {experimentType}')
            G = loadGraphForParameters(dataset, opinionDistribution)

            for i in range(numRepetitions):
                print(f'\tStarting repetition {i}')
                for parameterSet in parameters:
                    runExperimentsEstimateMeasures(G, dataset, numVertexSamples, opinionDistribution, parameterSet, experimentType)


def runExperimentsEstimateMeasures(G, dataset, numVertexSamples, opinionDistribution, parameterSet, experimentType):
    numVerticesToSample = np.max(numVertexSamples)
    vertices = range(G.numVertices)
    sampledVertices = np.random.choice(vertices, size=numVerticesToSample, replace=True)

    baseFilePath = f"{experimentsOutputFolderPath}/{dataset}_{opinionDistribution}_{experimentType}"
    statsFilePath = f"{baseFilePath}_stats.csv"
    opinionsFilePath = f"{baseFilePath}_opinions.csv"

    statsFile_exists = os.path.isfile(statsFilePath)
    opinionsFile_exists = os.path.isfile(opinionsFilePath)

    method = parameterSet.get('method')

    with open(statsFilePath, 'a') as statsFile, open(opinionsFilePath, 'a') as opinionsFile:
        if not statsFile_exists:
            if method == 'rw':
                statsFile.write('numSampledVertices,t,queries,time,numActualVertices\n')
            else:
                statsFile.write('numSampledVertices,numSteps,numWalks,queries,time,numActualVertices\n')

        if not opinionsFile_exists:
            if method == 'rw':
                opinionsFile.write('vertexId,trueOpinion,estimatedOpinion,t,queries\n')
            else:
                opinionsFile.write('vertexId,trueOpinion,estimatedOpinion,numSteps,numWalks,queries\n')

        innateOpinions = Estimator.getGroundTruthInnateOpinions(G, sampledVertices, parameters=parameterSet)
        expressedOpinions, totalTime = Estimator.estimateExpressedOpinions(G, sampledVertices, parameterSet)

        queriesVal = parameterSet.get('queries', -1)

        # Write stats info
        if method == 'rw':
            t_val = parameterSet.get('t')
            statsFile.write(f"{len(sampledVertices)},{t_val},{queriesVal},{totalTime},{len(expressedOpinions)}\n")
        else:
            numSteps = parameterSet.get('numSteps')
            numWalks = parameterSet.get('numWalks')
            statsFile.write(f"{len(sampledVertices)},{numSteps},{numWalks},{queriesVal},{totalTime},{len(expressedOpinions)}\n")

        # Write opinions info
        groundTruthOpinions = G.z if 'givenS' in experimentType else G.s
        for u in expressedOpinions:
            if method == 'rw':
                t_val = parameterSet.get('t')
                opinionsFile.write(f"{u},{groundTruthOpinions[u]},{expressedOpinions[u]},{t_val},{queriesVal}\n")
            else:
                numSteps = parameterSet.get('numSteps')
                numWalks = parameterSet.get('numWalks')
                opinionsFile.write(f"{u},{groundTruthOpinions[u]},{expressedOpinions[u]},{numSteps},{numWalks},{queriesVal}\n")



def loadGraphForParameters(dataset, opinionDistribution):
    prefix = '../include/OpinionQuantities-mine/outputs'
    graphFile = f'{prefix}/{dataset}_G.txt'
    expressedOpinionsFile = f'{prefix}/{dataset}_{opinionDistribution}_z.txt'
    innateOpinionsFile = f'{prefix}/{dataset}_{opinionDistribution}_s.txt'
    measuresFile = f'{prefix}/{dataset}_{opinionDistribution}_measures.txt'

    G = GraphReader.graphFromSparseCSV(graphFile, expressedOpinionsFile, innateOpinionsFile, measuresFile, separator=' ')
    print(f'\tRead graph {dataset} with {G.numVertices} vertices and {G.numEdges} edges.')

    return G
