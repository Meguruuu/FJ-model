#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <queue>
#include <vector>
#include <algorithm>
#include <random>
#include <cstring>
#include <math.h>
#include <stdlib.h>
#include <time.h>
#include <chrono>
#include <omp.h>

typedef long vertexId;

class Graph
{
public:
	std::vector<double> degrees;
	std::vector<std::vector<vertexId>> neighbors;
	std::vector<std::vector<double>> cumulativeDegrees;
};

long numSteps;
long numWalks;
std::default_random_engine generator;

Graph readGraph(std::string graphfile);
void addEdge(Graph &G, vertexId u, vertexId v, double weight);
std::vector<double> readOpinions(std::string filepath);
double estExpressedOpinion_power(Graph &G, vertexId u, std::vector<double> &s, int queries);
double estExpressedOpinion_rw(Graph &G, vertexId u, std::vector<double> &s, int t, int queries);
double RecursiveSolver(Graph &G, std::vector<double> &s, vertexId u, int &queries);
std::map<vertexId, double> estExpressedOpinions(Graph &G, std::vector<vertexId> vertices, std::vector<double> &s, int rwTimes, int queries);
std::map<vertexId, double> estAllExpressedOpinions(Graph &G, std::vector<double> &s, int rwTimes, int queries);
vertexId uniformlyRandomNeighbor(Graph &G, vertexId u, double moveToTake);

Graph readGraph(std::string graphfile)
{
	Graph G;
	std::ifstream inputfile(graphfile);
	if (inputfile.fail())
	{
		std::cerr << "ERROR: Could not open input file: " << graphfile << std::endl;
		return G;
	}

	vertexId n;
	inputfile >> n;

	G.degrees = std::vector<double>(n, 1);
	G.neighbors = std::vector<std::vector<vertexId>>(n);

	vertexId u, v;
	double weight;
	while (inputfile >> u >> v >> weight)
	{
		addEdge(G, u, v, weight);
	}
	return G;
}

void addEdge(Graph &G, vertexId u, vertexId v, double weight)
{
	G.neighbors[u].push_back(v);
	G.neighbors[v].push_back(u);
	G.degrees[u] += weight;
	G.degrees[v] += weight;
}

std::vector<double> readOpinions(std::string filepath)
{
	std::vector<double> opinions;
	std::ifstream inputfile(filepath);
	if (inputfile.fail())
	{
		std::cerr << "ERROR: Could not open input file: " << filepath << std::endl;
		return opinions;
	}
	double opinion;
	while (inputfile >> opinion)
	{
		opinions.push_back(opinion);
	}
	return opinions;
}

int main(int argc, char **argv)
{
	std::string graphFilePath(argv[1]);
	numSteps = strtol(argv[2], NULL, 10);
	numWalks = strtol(argv[3], NULL, 10);
	std::string innateOpinionsFilePath(argv[4]);

	int rwTimes = -1;

	Graph G = readGraph(graphFilePath);
	std::vector<double> s = readOpinions(innateOpinionsFilePath);
	generator.seed(std::chrono::system_clock::now().time_since_epoch().count());

	std::map<vertexId, double> opinions;
	auto startTime = std::chrono::high_resolution_clock::now();

	std::vector<vertexId> vertices;

	int argOffset = 5;
	int queries = -1;
	for (int i = 5; i < argc; ++i)
	{
		if (strcmp(argv[i], "--rwSteps") == 0 && i + 1 < argc)
		{
			rwTimes = atoi(argv[i + 1]);
			i++;
		}
		else if (strcmp(argv[i], "--rwQueries") == 0 && i + 1 < argc)
		{
			queries = atoi(argv[i + 1]);
			i++;
		}
		else
		{
			argOffset = i;
			break;
		}
	}

	if (argc >= argOffset + 1 && strcmp(argv[argOffset], "--estAllOpinions") == 0)
	{
		opinions = estAllExpressedOpinions(G, s, rwTimes, queries);
	}
	else if (argc >= argOffset + 2 && strcmp(argv[argOffset], "--verticesFile") == 0)
	{
		std::ifstream vertexFile(argv[argOffset + 1]);
		vertexId v;
		while (vertexFile >> v)
		{
			vertices.push_back(v);
		}
		opinions = estExpressedOpinions(G, vertices, s, rwTimes, queries);
	}
	else
	{
		for (int i = argOffset; i < argc; ++i)
		{
			vertices.push_back(strtol(argv[i], NULL, 10));
		}
		opinions = estExpressedOpinions(G, vertices, s, rwTimes, queries);
	}
	auto endTime = std::chrono::high_resolution_clock::now();
	std::chrono::microseconds duration = std::chrono::duration_cast<std::chrono::microseconds>(endTime - startTime);
	std::cout << (double)duration.count() / 1000000 << std::endl;

	for (const auto &[u, opinion] : opinions)
	{
		printf("%ld %.8lf\n", u, opinion);
	}

	return 0;
}

std::map<vertexId, double> estAllExpressedOpinions(Graph &G, std::vector<double> &s, int rwTimes, int queries)
{
	std::vector<vertexId> vertices;
	for (size_t i = 0; i < G.neighbors.size(); i++)
	{
		vertices.push_back(i);
	}
	return estExpressedOpinions(G, vertices, s, rwTimes, queries);
}

std::map<vertexId, double> estExpressedOpinions(Graph &G, std::vector<vertexId> vertices, std::vector<double> &s, int rwTimes, int queries)
{
	std::map<vertexId, double> opinions;
	for (auto v : vertices)
		opinions[v] = s[v];

#pragma omp parallel for
	for (long i = 0; i < (long)vertices.size(); i++)
	{
		vertexId vertex = vertices[i];
		if (rwTimes == -1)
			opinions[vertex] = estExpressedOpinion_power(G, vertex, s, queries);
		else
			opinions[vertex] = estExpressedOpinion_rw(G, vertex, s, rwTimes, queries);
	}
	return opinions;
}

double estExpressedOpinion_power(Graph &G, vertexId u, std::vector<double> &s, int queries)
{
	double x_u = 0;
	std::uniform_real_distribution<double> uniformDistribution(0.0, 1.0);
	
	int rws = queries;
	long i = 0;
	for (i = 0; i < numWalks; i++)
	{
		vertexId currentVertex = u;
		long remainingSteps = numSteps;
		double x_walk = 0;
		int flag = 0;

		while (remainingSteps > 0)
		{
			if (rws == 0)
			{
				flag = 1;
				break;
			}
			x_walk += (s[currentVertex] / G.degrees[currentVertex]);

			double moveToTake = uniformDistribution(generator);
			remainingSteps -= 1;

			if (moveToTake <= 0.5)
			{
				currentVertex = uniformlyRandomNeighbor(G, currentVertex, moveToTake);
				if (currentVertex == -1)
					break;
			}
			rws--;
		}
		if (flag == 1)
		{
			break;
		}
		x_u += x_walk;
	}
	x_u=x_u / (double)(2 * i);
	return x_u;
}

vertexId uniformlyRandomNeighbor(Graph &G, vertexId u, double moveToTake)
{
	vertexId n = (vertexId)G.neighbors[u].size();
	moveToTake *= 2;
	vertexId neighborIndex = (vertexId)std::floor(moveToTake * (n + 1));
	return (neighborIndex >= n) ? -1 : G.neighbors[u][neighborIndex];
}

double RecursiveSolver(Graph &G, std::vector<double> &s, vertexId u, int &queries)
{
	std::uniform_real_distribution<double> uniformDistribution(0.0, 1.0);
	double moveToTake = uniformDistribution(generator);
	if (queries == 0)
		return 0.0;
	queries--;
	if (moveToTake * (double)(G.neighbors[u].size() + 1) >= (double)G.neighbors[u].size())
		return s[u];
	else
	{
		vertexId neighborIndex = (vertexId)std::floor(moveToTake * (G.neighbors[u].size() + 1));
		return RecursiveSolver(G, s, G.neighbors[u][neighborIndex], queries);
	}
}

double estExpressedOpinion_rw(Graph &G, vertexId u, std::vector<double> &s, int t, int queries)
{
	double answer = 0.0;
	int rws = queries;
	for (int i = 1; i <= t; i++)
	{
		double result = RecursiveSolver(G, s, u, rws);
		if (result == 0.0)
			return answer / (double)(i-1);
		answer += result;
	}
	return answer / (double)t;
}
