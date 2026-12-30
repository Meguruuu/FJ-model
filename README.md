To run our code, proceed with the following steps:
1. Download the datasets from [GitHub](https://github.com/Accelerator950113/OpinionQuantities/tree/main/data) and from the [Network Repository](https://networkrepository.com). Put the datasets into the directory `/include/OpinionQuantities-mine/data/`.
2. Move to the directory `include/OpinionQuantities-mine` and then type `sh generateDatasets.sh`.
3. Go to `implementation/` and build the C++ oracle by typing `g++ -O3 -Wall -fopenmp -std=c++11 oracle.cpp -o oracle`.
4. Modify the parameters in `main.py` for different datasets and experiment options.
5. Run the experiments by typing `python3 main.py`. 
6. Run the `DataProcess.py` for the experiments results.

