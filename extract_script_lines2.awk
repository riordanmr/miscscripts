# extract_script_lines.awk - AWK script to read a file containing
# the script of a play and separate the lines spoken by each character.
# The script assumes that each line of dialogue starts with the character's
# name followed by a colon (e.g., "HAMLET: To be, or not to be...").
# Lines that start with SCENE are ignored.
# The output will be a file for each line of dialogue.
# Filenames are named after the character speaking, followed by a two-digit index (e.g., "daniel01.txt").
# 
# Sample input:
# DANIEL: I was just thinking about the Roman Empire.	
#
# Usage: awk -f ~/Documents/GitHub/miscscripts/extract_script_lines2.awk entire.txt   
#
# Mark Riordan  2026-11-28

BEGIN {
	bPrependIndex = 1
	nextIndex = 1
}

function parseLine(line,  sepPos, leftSide) {
	sepPos = index(line, ":")
	if (sepPos == 0) {
		return 0
	}

	leftSide = substr(line, 1, sepPos - 1)
	if (leftSide !~ /^[A-Z .]+$/) {
		return 0
	}

	character = leftSide
	speech = substr(line, sepPos + 1)
	if(substr(speech,1,1)==" ") {
		speech = substr(speech, 2)
	}
	return 1
}

function computeFilename(charName,  idx, filename) {
	charName = tolower(charName)
	gsub(/[^a-z]/, "", charName)
	idx = aryNumLinesPerChar[charName] + 1
	aryNumLinesPerChar[charName] = idx
	if(bPrependIndex) {
		filename = sprintf("script-%-2.2d-%s%2.2d.txt", nextIndex, charName, idx)
	} else {
		filename = sprintf("%s%2.2d.txt", charName, idx)
	}
	nextIndex++
	return filename
}

!/^SCENE/ {
    if (parseLine($0, sepPos, leftSide)) {
		filename = computeFilename(character) 
        # print filename
		#speech = "... " speech
		print speech > filename
		close(filename)
		if(length(filenames) > 0) {
			filenames = filenames " "
		}
		filenames = filenames filename
    }
}

END {
	if(length(filenames) > 0) {
		print "Generated files: " filenames
	}
}	
