#! /usr/bin/env python
# -*- coding: utf-8 -*-

# 	* Copyright (C) 2013 Adiscon GmbH.
#	* This file is part of RSyslog
#	* 
#	* rsyslog factory settings
#	*

from buildbot.process.factory import BuildFactory
from buildbot.steps.source.github import GitHub
from buildbot.steps.shell import ShellCommand
from buildbot.steps.shell import Configure 

from master_includes import appendSchedulers
from master_includes import appendBuilders

# --- libfastjson factory settings
factoryLibFastJson = BuildFactory()
factoryLibFastJson.addStep(GitHub(repourl=repoGitUrl, mode='full', retryFetch=True))
factoryLibFastJson.addStep(ShellCommand(command=["autoreconf", "--force", "--verbose", "--install"]))
factoryLibFastJson.addStep(ShellCommand(command=["./configure", "--enable-performance-testbench"], logfiles={"config.log": "config.log"}))
factoryLibFastJson.addStep(ShellCommand(command=["make"]))
factoryLibFastJson.addStep(ShellCommand(command=["make", "check", "V=0"], logfiles={"test-suite.log": "tests/test-suite.log"}, lazylogfiles=True, maxTime=3600))

factoryLibFastJsonFedora23 = BuildFactory()
factoryLibFastJsonFedora23.addStep(GitHub(repourl=repoGitUrl, mode='full', retryFetch=True))
factoryLibFastJsonFedora23.addStep(ShellCommand(command=["autoreconf", "--force", "--verbose", "--install"]))
factoryLibFastJsonFedora23.addStep(ShellCommand(command=["./configure"], logfiles={"config.log": "config.log"}))
factoryLibFastJsonFedora23.addStep(ShellCommand(command=["make"]))
factoryLibFastJsonFedora23.addStep(ShellCommand(command=["make", "check", "V=0"], logfiles={"test-suite.log": "tests/test-suite.log"}, lazylogfiles=True, maxTime=3600))

factoryLibFastJsonFedora64 = BuildFactory()
factoryLibFastJsonFedora64.addStep(GitHub(repourl=repoGitUrl, mode='full', retryFetch=True))
factoryLibFastJsonFedora64.addStep(ShellCommand(command=["autoreconf", "--force", "--verbose", "--install"]))
factoryLibFastJsonFedora64.addStep(ShellCommand(command=["./configure"], logfiles={"config.log": "config.log"}))
factoryLibFastJsonFedora64.addStep(ShellCommand(command=["make"]))
factoryLibFastJsonFedora64.addStep(ShellCommand(command=["make", "check", "V=0"], lazylogfiles=True, logfiles={"test-suite.log": "tests/test-suite.log"}, maxTime=3600))
factoryLibFastJsonFedora64.addStep(ShellCommand(command=["bash", "-c", "if [ -f CI/try_merge.sh ] ; then CI/try_merge.sh ; fi"], lazylogfiles=True, logfiles={"test-suite.log": "tests/test-suite.log"}))

# FREEBSD
factoryLibFastJsonFreeBsd = BuildFactory()
factoryLibFastJsonFreeBsd.addStep(GitHub(repourl=repoGitUrl, mode='full', retryFetch=True))
factoryLibFastJsonFreeBsd.addStep(ShellCommand(command=["autoreconf", "--force", "--verbose", "--install"]))
factoryLibFastJsonFreeBsd.addStep(ShellCommand(command=["./configure", "--prefix=/usr"], logfiles={"config.log": "config.log"}))
factoryLibFastJsonFreeBsd.addStep(ShellCommand(command=["make"]))
factoryLibFastJsonFreeBsd.addStep(ShellCommand(command=["make", "check", "V=0"], logfiles={"test-suite.log": "tests/test-suite.log"}, lazylogfiles=True, maxTime=3600))
# ---

#Add libfastjson builders for main repo
appendBuilders( lc, 'rsyslog', 'libfastjson',
		factoryLibFastJson,		# Debian 
		factoryLibFastJson,		# Raspbian 
		factoryLibFastJsonFreeBsd,	# Freebsd 
		factoryLibFastJson,		# Suse 
		factoryLibFastJson,		# Centos6
		factoryLibFastJson,		# Centos7
		factoryLibFastJsonFedora23,	# Fedora23
		factoryLibFastJsonFedora64,	# Fedora64
		factoryLibFastJson,		# Ubuntu
		factoryLibFastJson,		# Ubuntu16
		None,				# Solaris10x64
		None,				# Solaris10sparc
		None,				# Solaris11x64
		None,				# Solaris11sparc
		factoryLibFastJson,		# UbuntuCron
		factoryLibFastJson,		# DockerUbuntu
		factoryLibFastJson,		# DockerUbuntu18
		factoryLibFastJson,		# DockerUbuntu18on18
		factoryLibFastJson		# DockerCentos7
		)
