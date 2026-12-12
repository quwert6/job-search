/*
author: jack howard
title: jobSearch.html
desc: script for index.html; initially meant to do the bulk of the work
*/

//I am having issues with the imports. Based on what I read online it is likely due to important security features in the browser. 
//While I want to avoid turning them off to make this work if I can't find a better way of handling it then it is better than
//having nothing work. If this is still the case I will reccomend using it in a VM for added security. 

//imports
//import * as fs from "node:fs";
//import * as http from 'node:http';
//import { log } from 'node:console';

//constants
//const fileUrl = 'http://example.com/file.txt';
//const destination = 'downloaded_file.txt';
//const file = fs.createWriteStream(destination);

//elements from index
let jobTitle = document.getElementById("job_title_input");
let submitButton = document.getElementById("submit_button");

//currently just moves the user to the results page; as I relearn javascript it will likely also give the results page script the
//information needed to run the program.
function submit(){
    location.replace('./results.html');
}

submitButton.addEventListener("click",submit);