#!/bin/zsh

for OPINIONTYPE in 1 2 4
do 
	#Flickr Flixster Pokec TwitterFollows YouTube LiveJournal Advogato
	for DATASET in Pokec TwitterFollows GooglePlus
	do
		julia Main.jl $DATASET $OPINIONTYPE
	done
done
