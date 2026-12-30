import Eval
import Disagreement

#Datasets

#datasets = ['TwitterFollows']
#datasets = ['GooglePlus']
datasets = ['Pokec']


opinionDistributions = ['Uniform']
 
#option = 1 for the first experiment, option = 2 for the second experiment

option = 1
#option =2 

Eval.runExperiments(datasets, opinionDistributions, option)

