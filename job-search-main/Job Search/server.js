/*
author: jack howard
title: server.js
desc: server script for node.js; was initially the server.js of a project from another class but was gutted to fit this project
      Currently the only function it has is to set up the server with nodeJS
*/


import * as exp from "express";

//imports for other scripts
//while trying to get imports to work in jobSearch I saw it kept saying that the imports only work at the top scope of a module
//
import * as http from 'node:http';
import * as fs from "node:fs";
import { log } from 'node:console';


import pkg from 'express'
const { express } = pkg;
const app = pkg();
var sender = {};


app.use(exp.static("public"));
app.set("view engine", "ejs");
app.listen(3000);
console.log("server active");
