window.FDE = {
 "generated": "2026-12-14",
 "programme": {
  "title": "Certificate in Forward Deployed Engineering",
  "start": "2026-11-23",
  "weeks": 122,
  "courses": 42,
  "written": 22
 },
 "terms": [
  {
   "n": 1,
   "name": "Foundations",
   "weeks": "1–20",
   "blurb": "How a computer, a network and a program actually work, from nothing.",
   "courses": [
    "FDE-100",
    "FDE-105",
    "FDE-110",
    "FDE-120",
    "FDE-130",
    "FDE-140"
   ]
  },
  {
   "n": 2,
   "name": "Software craft",
   "weeks": "21–42",
   "blurb": "Build a tested full-stack application and learn why every piece exists.",
   "courses": [
    "FDE-200",
    "FDE-205",
    "FDE-210",
    "FDE-215",
    "FDE-220",
    "FDE-225",
    "FDE-230",
    "FDE-240"
   ]
  },
  {
   "n": 3,
   "name": "Product and platform",
   "weeks": "43–62",
   "blurb": "Ship to a real customer under real constraints: mobile, integrations, design.",
   "courses": [
    "FDE-300",
    "FDE-305",
    "FDE-310",
    "FDE-315",
    "FDE-320",
    "FDE-325",
    "FDE-330"
   ]
  },
  {
   "n": 4,
   "name": "Infrastructure",
   "weeks": "63–84",
   "blurb": "Deploy it, observe it, secure it, and stay awake when it breaks.",
   "courses": [
    "FDE-400"
   ]
  },
  {
   "n": 5,
   "name": "Data and AI",
   "weeks": "85–104",
   "blurb": "Pipelines, retrieval, evaluation and the dashboards that tell the truth.",
   "courses": []
  },
  {
   "n": 6,
   "name": "Client delivery",
   "weeks": "105–122",
   "blurb": "Scope it, price it, run the engagement, then get hired.",
   "courses": []
  }
 ],
 "courses": [
  {
   "code": "FDE-100",
   "slug": "introduction-to-fde",
   "title": "Introduction to Forward Deployed Engineering",
   "short": "Introduction to FDE",
   "lede": "What the job is, one week of it hour by hour, exactly who hires for it — and a working mental model of the machine, the network and the program, so that nothing later has to be taken on faith.",
   "term": 1,
   "term_name": "Foundations",
   "weeks": "1–3",
   "credits": 2,
   "pages": 70,
   "labs": 3,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The job",
     "blurb": "Before spending three years learning to do a job, make sure you know what the job is. This part is concrete and free of hype: a week of the work, hour by hour, then the market and the interview that guards it.",
     "chapters": [
      {
       "n": "01",
       "title": "What a forward deployed engineer actually does",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "What is a forward deployed engineer?",
         "search": "https://www.youtube.com/results?search_query=forward+deployed+engineer+explained",
         "video_id": null,
         "note": "12–20 min; watch two different explanations and note where they disagree"
        },
        {
         "title": "A day in the life of a solutions engineer",
         "search": "https://www.youtube.com/results?search_query=forward+deployed+engineer+day+in+the+life",
         "video_id": null,
         "note": "15 min; listen for how much of the day is conversation"
        }
       ]
      },
      {
       "n": "02",
       "title": "One week in the work, hour by hour",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "How to run a customer discovery interview",
         "search": "https://www.youtube.com/results?search_query=customer+discovery+interview+questions+startup",
         "video_id": null,
         "note": "20 min; ignore the startup framing, keep the question patterns"
        },
        {
         "title": "Time zones, UTC and why your dates are wrong",
         "search": "https://www.youtube.com/results?search_query=time+zones+utc+explained+programming",
         "video_id": null,
         "note": "10 min; you will hit this bug in week 3"
        }
       ]
      },
      {
       "n": "03",
       "title": "Who hires you, and what they screen for",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "What Palantir looks for in forward deployed engineers",
         "search": "https://www.youtube.com/results?search_query=palantir+forward+deployed+engineer+interview",
         "video_id": null,
         "note": "15–25 min; note every question they ask about communication"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "The machine",
     "blurb": "Three chapters that give every later course somewhere to put its details: the computer, the network, and what it means for a program to run.",
     "chapters": [
      {
       "n": "04",
       "title": "The machine, in one chapter",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Crash Course Computer Science, episodes 1–4",
         "search": "https://www.youtube.com/results?search_query=crash+course+computer+science+episode+1",
         "video_id": null,
         "note": "40 min total; the best short explanation of processor, memory and files"
        },
        {
         "title": "How does a computer work? (any strong explainer)",
         "search": "https://www.youtube.com/results?search_query=how+does+a+computer+work+explained",
         "video_id": null,
         "note": "15 min; pick one with diagrams rather than animations of sparks"
        }
       ]
      },
      {
       "n": "05",
       "title": "The internet in one chapter",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "How the internet works in 5 minutes",
         "search": "https://www.youtube.com/results?search_query=how+the+internet+works+5+minutes",
         "video_id": null,
         "note": "5 min; a map, not the territory"
        },
        {
         "title": "DNS explained",
         "search": "https://www.youtube.com/results?search_query=dns+explained+simply",
         "video_id": null,
         "note": "10 min; watch for the resolver, not the root servers"
        },
        {
         "title": "HTTP crash course",
         "search": "https://www.youtube.com/results?search_query=http+crash+course+requests+responses",
         "video_id": null,
         "note": "20 min; the request/response format matters more than the history"
        }
       ]
      },
      {
       "n": "06",
       "title": "What “running a program” means",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "CS50P, Lecture 0 (functions and variables)",
         "search": "https://cs50.harvard.edu/python/",
         "video_id": null,
         "note": "2 h; watch at 1.5× and type every example"
        },
        {
         "title": "How to read a Python traceback",
         "search": "https://www.youtube.com/results?search_query=how+to+read+python+traceback",
         "video_id": null,
         "note": "10 min; this single skill saves more time than any other"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "The work",
     "blurb": "Reading code, writing code, and the three weeks laid out day by day. By the end you have a public artefact, three labs and an exam you either passed or did not.",
     "chapters": [
      {
       "n": "07",
       "title": "Your first program that does something real",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Python file input and CSV",
         "search": "https://www.youtube.com/results?search_query=python+csv+file+reading+writing",
         "video_id": null,
         "note": "20 min; Corey Schafer's version is the clearest"
        },
        {
         "title": "Python dictionaries explained",
         "search": "https://www.youtube.com/results?search_query=python+dictionaries+explained",
         "video_id": null,
         "note": "15 min; focus on `defaultdict` at the end"
        }
       ]
      },
      {
       "n": "08",
       "title": "Reading code you did not write",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "\"How to read code\" — any senior engineer walkthrough",
         "search": "https://www.youtube.com/results?search_query=how+to+read+code+senior+engineer",
         "video_id": null,
         "note": "20–30 min; watch how they navigate, not what they conclude"
        }
       ]
      },
      {
       "n": "09",
       "title": "Your first three weeks, day by day",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "How to learn to code without tutorial hell",
         "search": "https://www.youtube.com/results?search_query=how+to+avoid+tutorial+hell",
         "video_id": null,
         "note": "15 min; watch it when you feel like watching another tutorial instead of building"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "The method",
     "blurb": "Setup, conversation and learning. These three chapters are what separate someone who finishes three years of this from someone who starts six courses.",
     "chapters": [
      {
       "n": "10",
       "title": "Set up your machine properly, once",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Python installation on Windows, done properly",
         "search": "https://www.youtube.com/results?search_query=install+python+windows+add+to+path",
         "video_id": null,
         "note": "8 min; ignore any video that tells you to disable security settings"
        },
        {
         "title": "VS Code in 20 minutes",
         "search": "https://www.youtube.com/results?search_query=vs+code+tutorial+beginners+2024",
         "video_id": null,
         "note": "20 min; stop after the terminal section"
        }
       ]
      },
      {
       "n": "11",
       "title": "The conversation is the technical skill",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "The Mom Test, in 20 minutes (Rob Fitzpatrick)",
         "search": "https://www.youtube.com/results?search_query=the+mom+test+rob+fitzpatrick+talk",
         "video_id": null,
         "note": "20 min; the three rules are the whole chapter"
        },
        {
         "title": "How to run a discovery call",
         "search": "https://www.youtube.com/results?search_query=discovery+call+software+consulting",
         "video_id": null,
         "note": "15 min; watch for the questions, not the sales technique"
        }
       ]
      },
      {
       "n": "12",
       "title": "How to learn this without tutorial hell",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "How to learn anything faster (any credible version)",
         "search": "https://www.youtube.com/results?search_query=how+to+learn+programming+faster+deliberate+practice",
         "video_id": null,
         "note": "15 min; ignore productivity theatre, keep the feedback loop"
        }
       ]
      },
      {
       "n": "13",
       "title": "Where this goes: the three-year map",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Where this goes: the three-year map — lecture (search: forward deployed engineer)",
         "search": "https://www.youtube.com/results?search_query=forward+deployed+engineer+where+goes+three+year+map",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Appendix",
     "title": "Reference",
     "blurb": "The term-1 timetable, fifty questions to test yourself, and the vocabulary — reference pages, not reading pages.",
     "chapters": [
      {
       "n": "13",
       "title": "Glossary",
       "kicker": "Appendix A",
       "videos": [
        {
         "title": "Glossary — lecture (search: forward deployed engineer)",
         "search": "https://www.youtube.com/results?search_query=forward+deployed+engineer+glossary",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "The first twenty weeks at a glance",
       "kicker": "Appendix B",
       "videos": [
        {
         "title": "The first twenty weeks — lecture (search: forward deployed engineer)",
         "search": "https://www.youtube.com/results?search_query=forward+deployed+engineer+first+twenty+weeks",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Fifty questions to test yourself",
       "kicker": "Appendix C",
       "videos": [
        {
         "title": "Fifty questions to test yourself — lecture (search: forward deployed engineer)",
         "search": "https://www.youtube.com/results?search_query=forward+deployed+engineer+fifty+questions+test+yourself",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 16,
   "videos": 25,
   "embedded": 0,
   "files": {
    "book": "../build/fde-100/FDE-100-book.pdf",
    "labs": "../build/fde-100/FDE-100-labs.pdf",
    "answers": "../build/fde-100/FDE-100-answers.pdf",
    "pack": "../build/fde-100/FDE-100-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-105",
   "slug": "tools-of-the-trade",
   "title": "Tools of the Trade: Unix, Git, Editors",
   "short": "Tools of the Trade",
   "lede": "The shell, the text toolbox, version control and the editor — learned by using them on real files, until the terminal is the shortest path between a question and an answer.",
   "term": 1,
   "term_name": "Foundations",
   "weeks": "4–6",
   "credits": 2,
   "pages": 90,
   "labs": 4,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The shell is the interface",
     "blurb": "What a terminal is, how the filesystem is arranged, and what is actually running when a command hangs. Three chapters, no assumptions.",
     "chapters": [
      {
       "n": "01",
       "title": "Why the terminal, and why yours will be Git Bash",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 1: The Shell",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+1+the+shell",
         "video_id": null,
         "note": "45 min; the canonical lecture, assumes nothing"
        },
        {
         "title": "Git for Windows: what Git Bash is",
         "search": "https://www.youtube.com/results?search_query=git+bash+windows+tutorial+for+beginners",
         "video_id": null,
         "note": "15 min; skip to the part about line endings if you already installed"
        }
       ]
      },
      {
       "n": "02",
       "title": "Files, paths, and the six commands you use every day",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 2: Shell Tools and Scripting",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+2+shell+tools",
         "video_id": null,
         "note": "50 min; `find`, `grep`, `xargs`, and why quoting matters"
        },
        {
         "title": "Core Unix commands in 15 minutes",
         "search": "https://www.youtube.com/results?search_query=linux+commands+for+beginners+ls+cd+grep",
         "video_id": null,
         "note": "Use as a refresher, not a substitute for typing"
        }
       ]
      },
      {
       "n": "03",
       "title": "Processes, permissions, and what is actually running",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 5: Command-line Environment",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+5+command+line+environment",
         "video_id": null,
         "note": "45 min; job control, environment variables, dotfiles"
        },
        {
         "title": "Linux permissions explained",
         "search": "https://www.youtube.com/results?search_query=linux+file+permissions+chmod+explained",
         "video_id": null,
         "note": "20 min; the numeric form, drawn out"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Text is the data",
     "blurb": "The shell's real power is joining small programs with pipes. Then turning the result into a script that fails loudly rather than quietly corrupting something.",
     "chapters": [
      {
       "n": "04",
       "title": "Pipes and redirection: the shell as plumbing",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 2 (pipes and redirection section)",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+2+shell+tools",
         "video_id": null,
         "note": "The clearest 20 minutes on streams that exists"
        },
        {
         "title": "Unix pipelines in practice: log analysis",
         "search": "https://www.youtube.com/results?search_query=awk+log+analysis+command+line",
         "video_id": null,
         "note": "25 min; watch someone build a pipeline live"
        }
       ]
      },
      {
       "n": "05",
       "title": "grep, sed, awk: the text toolbox",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 2 (regex and grep section)",
         "search": "https://www.youtube.com/results?search_query=missing+semester+regex+grep+sed+awk",
         "video_id": null,
         "note": "30 min; the regex subset this chapter uses"
        },
        {
         "title": "awk in 20 minutes",
         "search": "https://www.youtube.com/results?search_query=awk+tutorial+20+minutes",
         "video_id": null,
         "note": "Column arithmetic and the END block"
        }
       ]
      },
      {
       "n": "06",
       "title": "Writing a shell script that doesn't lie",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 2 (scripting section)",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+2+shell+tools",
         "video_id": null,
         "note": "`set -euo pipefail` explained in context"
        }
       ]
      },
      {
       "n": "07",
       "title": "Automation: doing it to a thousand files",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "find and xargs in 20 minutes",
         "search": "https://www.youtube.com/results?search_query=find+xargs+tutorial+linux",
         "video_id": null,
         "note": "Batching and parallel execution"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Version control is memory",
     "blurb": "Git is four objects and three pointers. Once that is clear, branching, merging, conflicts and the reflog stop being scary commands and become a model you can reason from.",
     "chapters": [
      {
       "n": "08",
       "title": "Git is a filing cabinet, not a dropbox",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 6: Version Control (Git)",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+6+version+control",
         "video_id": null,
         "note": "80 min; the object model drawn from scratch"
        }
       ]
      },
      {
       "n": "09",
       "title": "The daily loop: add, commit, push",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 6 (the daily commands section)",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+6+git",
         "video_id": null,
         "note": "`add -p`, `diff`, `log`, and what the staging area is for"
        }
       ]
      },
      {
       "n": "10",
       "title": "Branches, conflicts, and the reflog",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 6 (branching and merging)",
         "search": "https://www.youtube.com/results?search_query=missing+semester+git+branching+merging",
         "video_id": null,
         "note": "Merge vs rebase, drawn"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "The machine you work on",
     "blurb": "The editor, the keys, and the traps. This part is about the surface you type into and the environment that follows you to every server.",
     "chapters": [
      {
       "n": "11",
       "title": "Editors that pay rent",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 3: Editors (Vim)",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+3+editors+vim",
         "video_id": null,
         "note": "50 min; the verb-motion model explained properly"
        }
       ]
      },
      {
       "n": "12",
       "title": "Keys, dotfiles, and a machine that is yours",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "MIT Missing Semester, Lecture 5 (dotfiles section)",
         "search": "https://www.youtube.com/results?search_query=missing+semester+lecture+5+dotfiles",
         "video_id": null,
         "note": "Portability, aliases and the reasoning"
        }
       ]
      },
      {
       "n": "13",
       "title": "When the terminal lies to you",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Debugging shell scripts: set -x and bash -x",
         "search": "https://www.youtube.com/results?search_query=bash+debugging+set+-x",
         "video_id": null,
         "note": "10 min; `bash -x script.sh` prints every command before running it"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "A repository other people can run",
     "blurb": "Two chapters that decide whether the project survives contact with another machine: one entry point instead of eleven README steps, and configuration that is explicit about what is code, what is a setting and what is a secret.",
     "chapters": [
      {
       "n": "14",
       "title": "Make, and the commands you stop retyping",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Make, and the commands you stop retyping — lecture (search: linux command line git)",
         "search": "https://www.youtube.com/results?search_query=linux+command+line+git+make+commands+stop+retyping",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Environment variables, secrets, and a setup that survives",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Environment variables, secrets, and a setup that survives — lecture (search: linux command line git)",
         "search": "https://www.youtube.com/results?search_query=linux+command+line+git+environment+variables+secrets+setup+survives",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Appendix",
     "title": "Reference",
     "blurb": "The commands, in the order you will reach for them.",
     "chapters": [
      {
       "n": "16",
       "title": "The cheat sheet",
       "kicker": "Appendix A",
       "videos": [
        {
         "title": "The cheat sheet — lecture (search: linux command line git)",
         "search": "https://www.youtube.com/results?search_query=linux+command+line+git+cheat+sheet",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 16,
   "videos": 21,
   "embedded": 0,
   "files": {
    "book": "../build/fde-105/FDE-105-book.pdf",
    "labs": "../build/fde-105/FDE-105-labs.pdf",
    "answers": "../build/fde-105/FDE-105-answers.pdf",
    "pack": "../build/fde-105/FDE-105-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-110",
   "slug": "computing-foundations",
   "title": "Computing Foundations: hardware, OS, networks, web",
   "short": "Computing Foundations",
   "lede": "What is actually inside the machine, what the operating system does with it, how a packet finds its way to a server, and what really happens between typing a URL and seeing a page.",
   "term": 1,
   "term_name": "Foundations",
   "weeks": "4–8",
   "credits": 3,
   "pages": 110,
   "labs": 5,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The machine you were given",
     "blurb": "Five components, one bottleneck, and the software layer that arbitrates between them. Everything slow you will ever experience is on this map.",
     "chapters": [
      {
       "n": "01",
       "title": "What is inside the box",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "What is inside the box — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+inside+box",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "Memory is the bottleneck",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Memory is the bottleneck — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=cpu+cache+memory+hierarchy+explained",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "The operating system's job",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "The operating system's job — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=operating+system+kernel+explained",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "04",
       "title": "Storage, filesystems, and where the bytes live",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Storage, filesystems, and where the bytes live — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+storage+filesystems+where+bytes+live",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "05",
       "title": "Virtual machines and containers on 8 GB",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Virtual machines and containers on 8 GB — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+virtual+machines+containers+8+gb",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "The network",
     "blurb": "Four protocols in order, each solving the problem the previous one left. Learn the order and every outage becomes a stage, not a mystery.",
     "chapters": [
      {
       "n": "06",
       "title": "Packets, IP addresses, and ports",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Packets, IP addresses, and ports — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+packets+ip+addresses+ports",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "07",
       "title": "DNS: names into numbers",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "DNS: names into numbers — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+dns+names+numbers",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "08",
       "title": "TCP, TLS, and what \"secure\" means",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "TCP, TLS, and what \"secure\" means — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+tcp+tls+secure+means",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "HTTP: the request and the response",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "HTTP: the request and the response — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+http+request+response",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "The web",
     "blurb": "The browser as a runtime, the path a page takes from a server to your screen, and the machines that serve it.",
     "chapters": [
      {
       "n": "10",
       "title": "The browser is a runtime",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "The browser is a runtime — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+browser+runtime",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "11",
       "title": "How a page actually arrives",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "How a page actually arrives — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+page+arrives",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "12",
       "title": "Servers, hosting, and the cloud",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Servers, hosting, and the cloud — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+servers+hosting+cloud",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Making it work on a small machine",
     "blurb": "Ship something from the laptop you have, then learn the diagnosis order that turns a vague outage into a stage, a command and a sentence — and the arithmetic that says what breaks first.",
     "chapters": [
      {
       "n": "13",
       "title": "Ship a page from the laptop you have",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Ship a page from the laptop you have — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+ship+page+laptop+have",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "The troubleshooting playbook",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "The troubleshooting playbook — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+troubleshooting+playbook",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Reading someone else's architecture",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Reading someone else's architecture — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+reading+someone+else%27s+architecture",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Capacity: doing the arithmetic",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Capacity: doing the arithmetic — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+capacity+doing+arithmetic",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Things that fail, and things you rent",
     "blurb": "Five chapters on how software actually runs and what happens when it stops: processes and signals, the road from source to a running binary, where the milliseconds go, what the cloud is really selling, and how to survive the disk that dies.",
     "chapters": [
      {
       "n": "17",
       "title": "Processes, signals, and the kernel boundary",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Processes, signals, and the kernel boundary — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+processes+signals+kernel+boundary",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "From source to running program",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "From source to running program — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+source+running+program",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "Where the milliseconds go",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Where the milliseconds go — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+where+milliseconds+go",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "What you are actually renting",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "What you are actually renting — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+renting",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "Failure, backups, and the disk that dies",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Failure, backups, and the disk that dies — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+failure+backups+disk+dies",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Appendix",
     "title": "The one-page machine",
     "blurb": "Numbers worth remembering, the diagnostic ladder, and the terms this book uses without apology.",
     "chapters": [
      {
       "n": "22",
       "title": "Reference: numbers, ladder, glossary",
       "kicker": "Appendix A",
       "videos": [
        {
         "title": "Reference: numbers, ladder, glossary — lecture (search: computer science systems)",
         "search": "https://www.youtube.com/results?search_query=computer+science+systems+reference+numbers+ladder+glossary",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 22,
   "videos": 22,
   "embedded": 0,
   "files": {
    "book": "../build/fde-110/FDE-110-book.pdf",
    "labs": "../build/fde-110/FDE-110-labs.pdf",
    "answers": "../build/fde-110/FDE-110-answers.pdf",
    "pack": "../build/fde-110/FDE-110-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-120",
   "slug": "programming-i-python",
   "title": "Programming I: Python",
   "short": "Programming I: Python",
   "lede": "From the first traceback to a tested command-line tool: values, functions, text, files, APIs, tests and logs, built in the order you will need them.",
   "term": 1,
   "term_name": "Foundations",
   "weeks": "6–14",
   "credits": 4,
   "pages": 120,
   "labs": 8,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "First programs",
     "blurb": "The loop, the values, the decisions, and the functions. By the end of this part you can write a program that reads something, changes it and prints an answer.",
     "chapters": [
      {
       "n": "01",
       "title": "Python on the laptop you have",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Python on the laptop you have — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+python+laptop+have",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "Values, names and types",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Values, names, types — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+values+names+types",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Control flow, and the shape of a program",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Control flow, and the shape of a program — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+control+flow+shape+program",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "04",
       "title": "Functions, arguments, and the call stack",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Functions, arguments, and the call stack — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+functions+arguments+call+stack",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Data",
     "blurb": "Text, lists, dictionaries and files: the four structures that hold almost everything a program touches, and the traps each one sets.",
     "chapters": [
      {
       "n": "05",
       "title": "Text: strings, encodings, and the mess in between",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Text: strings, encodings, and the mess in between — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+text+strings+encodings+mess+between",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "Lists, tuples, and iteration",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Lists, tuples, and iteration — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+lists+tuples+iteration",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "07",
       "title": "Dictionaries and sets: the lookup structures",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Dictionaries and sets: the lookup structures — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+dictionaries+sets+lookup+structures",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "08",
       "title": "Files, paths, and CSV as data",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Files, paths, and CSV as data — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+files+paths+csv+data",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Structure",
     "blurb": "How a program fails, how it is split into modules, and when a class earns its keep instead of a dictionary.",
     "chapters": [
      {
       "n": "09",
       "title": "Errors, exceptions, and failing well",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Errors, exceptions, and failing well — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+errors+exceptions+failing",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "10",
       "title": "Modules, packages, and the standard library",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Modules, packages, and the standard library — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+modules+packages+standard+library",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "11",
       "title": "Classes, dataclasses, and when not to write either",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Classes, dataclasses, and when not to write either — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+classes+dataclasses+write+either",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "The world",
     "blurb": "APIs, tests and logs: the three things that separate a script that works on your machine from a tool that works on a customer's.",
     "chapters": [
      {
       "n": "12",
       "title": "Talking to APIs",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Talking to APIs — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+talking+apis",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "13",
       "title": "Testing with pytest",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Testing with pytest — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+testing+pytest",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "Debugging and logging",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Debugging and logging — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+debugging+logging",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Ship it",
     "blurb": "One complete tool, built in seven steps, with the tests, the README and the exit codes a customer needs. Then regexes, the layout that makes a project portable, and the chapter on reading code you did not write.",
     "chapters": [
      {
       "n": "15",
       "title": "The capstone: one script, built properly",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "The capstone: one script, built properly — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+capstone+script+built",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Type hints, and reading code you did not write",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Type hints, and reading code you did not write — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+type+hints+reading+code+did+write",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "Regular expressions, and text that fights back",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Regular expressions, and text that fights back — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+regular+expressions+text+fights+back",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "Project layout, virtual environments, and dependencies",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Project layout, virtual environments, and dependencies — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+project+layout+virtual+environments+dependencies",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "Dates, times, and JSON",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Dates, times, and JSON — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+dates+times+json",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "Decorators, generators, and context managers",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Decorators, generators, and context managers — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+decorators+generators+context+managers",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "Concurrency: threads, processes, and async",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Concurrency: threads, processes, and async — lecture (search: python programming)",
         "search": "https://www.youtube.com/results?search_query=python+programming+concurrency+threads+processes+async",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 21,
   "videos": 21,
   "embedded": 0,
   "files": {
    "book": "../build/fde-120/FDE-120-book.pdf",
    "labs": "../build/fde-120/FDE-120-labs.pdf",
    "answers": "../build/fde-120/FDE-120-answers.pdf",
    "pack": "../build/fde-120/FDE-120-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-130",
   "slug": "programming-ii-dsa",
   "title": "Programming II: Data Structures & Algorithms",
   "short": "Programming II: Data Structures & Algorithms",
   "lede": "Why some programs finish in a second and others in nine minutes: counting operations, the structures Python hides, sorting, searching, graphs and dynamic programming — measured, not memorised.",
   "term": 1,
   "term_name": "Foundations",
   "weeks": "14–20",
   "credits": 4,
   "pages": 110,
   "labs": 8,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "Cost",
     "blurb": "Before structures: how to tell whether a program is slow because of the machine or because of the shape of the loop, and how to say so precisely.",
     "chapters": [
      {
       "n": "01",
       "title": "The cost of the obvious",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "The cost of the obvious — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+cost+obvious",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "Counting operations, and saying it in big-O",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Counting operations, and saying it in big-O — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+counting+operations+saying+big+o",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Arrays, and the list you already use",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Arrays, and the list you already use — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+arrays+list+already+use",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "04",
       "title": "Recursion, and the cost of a call",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Recursion, and the cost of a call — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+recursion+cost+call",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Structures",
     "blurb": "The five containers behind almost every fast program: stack, queue, hash table, tree and heap. You build each one once, badly, then meet the one in the standard library.",
     "chapters": [
      {
       "n": "05",
       "title": "Stacks, queues and deques",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Stacks, queues and deques — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+stacks+queues+deques",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "Linked lists, and why Python rarely wants one",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Linked lists, and why Python rarely wants one — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+linked+lists+python+rarely+wants",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "07",
       "title": "Hashing: the dictionary under the dictionary",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Hashing: the dictionary under the dictionary — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+hashing+dictionary+under+dictionary",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "08",
       "title": "Trees, traversals, and the balance problem",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Trees, traversals, and the balance problem — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+trees+traversals+balance+problem",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "Heaps and priority queues",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Heaps and priority queues — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+heaps+priority+queues",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Order",
     "blurb": "Sorting and searching properly: the quadratic sorts and when they win, merge sort and Timsort, quicksort's worst case, and binary search's one invariant.",
     "chapters": [
      {
       "n": "10",
       "title": "The quadratic sorts",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "The quadratic sorts — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+quadratic+sorts",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "11",
       "title": "Divide and conquer: merge sort",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Divide and conquer: merge sort — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+divide+conquer+merge+sort",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "12",
       "title": "Quicksort, pivots, and the worst case",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Quicksort, pivots, and the worst case — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+quicksort+pivots+worst+case",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "13",
       "title": "Binary search, and the invariant that makes it work",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Binary search, and the invariant that makes it work — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+binary+search+invariant+makes+work",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Graphs and hard problems",
     "blurb": "Anything with connections is a graph: services, routes, dependencies, people. Then two techniques for problems that look exponential and are not.",
     "chapters": [
      {
       "n": "14",
       "title": "Graphs: representation, BFS and DFS",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Graphs: representation, BFS and DFS — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+graphs+representation+bfs+dfs",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Shortest paths, and why Dijkstra is greedy but correct",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Weighted shortest paths: Dijkstra — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+weighted+shortest+paths+dijkstra",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Dynamic programming: memo, table, and edit distance",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Dynamic programming: overlapping subproblems — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+dynamic+programming+overlapping+subproblems",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "Tries and prefix search",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Tries, heaps, and choosing the right structure — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+tries+heaps+choosing+right+structure",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "Choosing: a table and four real tickets",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Choosing: a table and four real tickets — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+choosing+table+four+real+tickets",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "The rest of the toolbox",
     "blurb": "Five chapters that fill the gaps between a working solution and a professional one: why cheap operations are cheap, the structure for connectivity, text at scale, the arithmetic under everything, and how to think when someone is waiting.",
     "chapters": [
      {
       "n": "19",
       "title": "Amortised analysis: why the worst case is not the cost",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Amortised analysis: why the worst case is not the cost — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+amortised+analysis+worst+case+cost",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "Union-find: the structure for \"are these connected?\"",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Union-find: the structure for \"are these connected?\" — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+union+find+structure+these+connected",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "Strings: matching, hashing, and the cost of concatenation",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Strings: matching, hashing, and the cost of concatenation — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+strings+matching+hashing+cost+concatenation",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "Bits: masks, sets, and the arithmetic under everything",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Bits: masks, sets, and the arithmetic under everything — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+bits+masks+sets+arithmetic+under+everything",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "23",
       "title": "Problem solving when someone is waiting",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Problem solving when someone is waiting — lecture (search: data structures and algorithms)",
         "search": "https://www.youtube.com/results?search_query=data+structures+and+algorithms+problem+solving+someone+waiting",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 23,
   "videos": 23,
   "embedded": 0,
   "files": {
    "book": "../build/fde-130/FDE-130-book.pdf",
    "labs": "../build/fde-130/FDE-130-labs.pdf",
    "answers": "../build/fde-130/FDE-130-answers.pdf",
    "pack": "../build/fde-130/FDE-130-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-140",
   "slug": "mathematics-i",
   "title": "Mathematics I: discrete maths and complexity",
   "short": "Mathematics I",
   "lede": "Sets, logic and proof, relations and counting, modular arithmetic and recurrences, graphs and complexity classes — the maths you actually use when you write a specification, an access rule or a performance claim.",
   "term": 1,
   "term_name": "Foundations",
   "weeks": "8–20",
   "credits": 3,
   "pages": 100,
   "labs": 6,
   "kind": "maths",
   "parts": [
    {
     "kicker": "Part One",
     "title": "Statements and proof",
     "blurb": "The vocabulary of exactness: sets, propositions, quantifiers, and the four proof shapes that cover almost every argument you will make about code.",
     "chapters": [
      {
       "n": "01",
       "title": "Why proof, and what this course is not",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Why proof, and what this course is not — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+proof+course",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "Sets: the language of specifications",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Sets: the language of specifications — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+sets+language+specifications",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Logic, quantifiers, and the negation of a requirement",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Logic, quantifiers, and the negation of a requirement — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+logic+quantifiers+negation+requirement",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "04",
       "title": "Proof: direct, contrapositive, contradiction, induction",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Proof: direct, contrapositive, contradiction, induction — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+proof+direct+contrapositive+contradiction+induction",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Structure and counting",
     "blurb": "Relations that sort data and relations that decide access, functions that lose information, and the counting rules that tell you how big a problem really is.",
     "chapters": [
      {
       "n": "05",
       "title": "Relations, equivalence and order",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Relations, equivalence and order — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+relations+equivalence+order",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "Functions, injections, and the pigeonhole principle",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Functions, injections, and the pigeonhole principle — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+functions+injections+pigeonhole+principle",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "07",
       "title": "Counting: permutations, combinations, inclusion–exclusion",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Counting: permutations, combinations, inclusion–exclusion — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+counting+permutations+combinations+inclusion+exclusion",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Numbers",
     "blurb": "Arithmetic under a modulus, the algorithm that has protected every password you have typed, and the recurrences that predict what a recursive function will cost.",
     "chapters": [
      {
       "n": "08",
       "title": "Modular arithmetic and the Euclidean algorithm",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Modular arithmetic and the Euclidean algorithm — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+modular+arithmetic+euclidean+algorithm",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "RSA, hashing, and why a modulus is a one-way door",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "RSA, hashing, and why a modulus is a one-way door — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+rsa+hashing+modulus+way+door",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "10",
       "title": "Recurrences: predicting what recursion costs",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Recurrences: predicting what recursion costs — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+recurrences+predicting+recursion+costs",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Graphs and limits",
     "blurb": "The structure behind dependencies, permissions and networks; the formal meaning of big-O; and the honest answer to \"can we make it faster\".",
     "chapters": [
      {
       "n": "11",
       "title": "Graph theory: trees, connectivity, colouring",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Graph theory: trees, connectivity, colouring — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+graph+theory+trees+connectivity+colouring",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "12",
       "title": "Asymptotics, properly: limits, lower bounds, averages",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Asymptotics, properly: limits, lower bounds, averages — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+asymptotics+limits+lower+bounds+averages",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "13",
       "title": "P, NP, and the problems to stop optimising",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "P, NP, and the problems to stop optimising — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+p+np+problems+stop+optimising",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Quantitative tools",
     "blurb": "Four instruments used constantly and taught rarely: bit representation, evaluated sums, bitset and matrix algebra, and the arithmetic of rare failures.",
     "chapters": [
      {
       "n": "14",
       "title": "Bits, bases, and what a number actually is",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Bits, bases, and what a number actually is — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+bits+bases+number",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Sums and series: totalling a loop",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Sums and series: totalling a loop — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+sums+series+totalling+loop",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Matrices, bitsets, and the algebra of graphs",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Matrices, bitsets, and the algebra of graphs — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+matrices+bitsets+algebra+graphs",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "The probability of failure, in the small",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "The probability of failure, in the small — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+probability+failure+small",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Six",
     "title": "The mathematics behind models",
     "blurb": "Five chapters for the work that comes after the proof: the algebra of transformations, the calculus of improvement, the probability of rare events, the statistics of uncertainty, and the arithmetic that breaks when it meets a real machine.",
     "chapters": [
      {
       "n": "19",
       "title": "Vectors, matrices, and what they transform",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Vectors, matrices, and what they transform — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+vectors+matrices+they+transform",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "Derivatives, gradients, and following the slope",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Derivatives, gradients, and following the slope — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+derivatives+gradients+following+slope",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "Random variables, expectation, and the distributions you meet",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Random variables, expectation, and the distributions you meet — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+random+variables+expectation+distributions+meet",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "Estimation, uncertainty, and experiments",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Estimation, uncertainty, and experiments — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+estimation+uncertainty+experiments",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "23",
       "title": "Floating point, stability, and when the maths breaks",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Floating point, stability, and when the maths breaks — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+floating+point+stability+maths+breaks",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Seven",
     "title": "Practice",
     "blurb": "Twelve worked problems of the kind the paper asks, with the reasoning and the marks, and the reference page you will keep coming back to.",
     "chapters": [
      {
       "n": "18",
       "title": "Worked problems, with the reasoning shown",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Worked problems, with the reasoning shown — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+worked+problems+reasoning+shown",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Appendix",
     "title": "Reference",
     "blurb": "Notation, identities, and proof templates.",
     "chapters": [
      {
       "n": "24",
       "title": "Notation, identities, and proof templates",
       "kicker": "Reference",
       "videos": [
        {
         "title": "Notation, identities, and proof templates — lecture (search: mathematics for computer science)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+computer+science+notation+identities+proof+templates",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 24,
   "videos": 24,
   "embedded": 0,
   "files": {
    "book": "../build/fde-140/FDE-140-book.pdf",
    "labs": "../build/fde-140/FDE-140-labs.pdf",
    "answers": "../build/fde-140/FDE-140-answers.pdf",
    "pack": "../build/fde-140/FDE-140-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-200",
   "slug": "web-fundamentals",
   "title": "Web Fundamentals: HTML, CSS, JavaScript",
   "short": "Web Fundamentals",
   "lede": "The browser as a machine: documents, the cascade, the box model, layout, events, the network and performance — built from first principles and shipped as one real page.",
   "term": 2,
   "term_name": "Software craft",
   "weeks": "21–26",
   "credits": 3,
   "pages": 110,
   "labs": 8,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The document",
     "blurb": "From a request to a tree: what HTML is for, how to write it so machines and people can read it, and how a form becomes a request.",
     "chapters": [
      {
       "n": "01",
       "title": "What the browser actually does",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "What the browser actually does — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+browser",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "Semantic HTML, and the tree underneath",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Semantic HTML, and the tree underneath — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+semantic+html+tree+underneath",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Forms, validation, and the request they build",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Forms, validation, and the request they build — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+forms+validation+request+they+build",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "04",
       "title": "Accessibility: the parts that are testable",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Accessibility: the parts that are testable — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+accessibility+parts+testable",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Style and layout",
     "blurb": "Why a rule applies, why a box is that wide, and how a layout survives a phone. The cascade and the box model are algorithms, and you will implement both.",
     "chapters": [
      {
       "n": "05",
       "title": "The cascade, specificity, and inheritance",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "The cascade, specificity, and inheritance — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+cascade+specificity+inheritance",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "The box model, and where the width goes",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "The box model, and where the width goes — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+box+model+where+width+goes",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "07",
       "title": "Flexbox: one axis at a time",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Flexbox: one axis at a time — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+flexbox+axis+time",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "08",
       "title": "Grid, breakpoints, and responsive layout",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Grid, breakpoints, and responsive layout — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+grid+breakpoints+responsive+layout",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Behaviour",
     "blurb": "JavaScript as the DOM's scripting language: selecting, listening, fetching and holding state — with the event loop and the network in view.",
     "chapters": [
      {
       "n": "09",
       "title": "JavaScript for the DOM",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "JavaScript for the DOM — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+javascript+dom",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "10",
       "title": "Events: capture, target, bubble",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Events: capture, target, bubble — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+events+capture+target+bubble",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "11",
       "title": "fetch, HTTP and caching",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "fetch, HTTP and caching — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+fetch+http+caching",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "12",
       "title": "State, storage, and the single source of truth",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "State, storage, and the single source of truth — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+state+storage+single+source+truth",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Delivery",
     "blurb": "The page as a product: performance budgets, the critical path, and the audit you run before a customer sees it.",
     "chapters": [
      {
       "n": "13",
       "title": "Performance: the critical path and the budget",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Performance: the critical path and the budget — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+performance+critical+path+budget",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "Shipping a page, and the audit that precedes it",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Shipping a page, and the audit that precedes it — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+shipping+page+audit+precedes",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "",
     "title": "Part Five — The page in the real world",
     "blurb": "",
     "chapters": [
      {
       "n": "16",
       "title": "16-dom.md",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "The DOM, for real — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+dom+real",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "17-css-animation.md",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Custom properties, transitions, and animation — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+custom+properties+transitions+animation",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "18-http-caching.md",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Cache headers, and why your deploy did not take effect — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+cache+headers+deploy+did+take+effect",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "19-cookies-sessions.md",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Cookies, sessions, and being logged in — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+cookies+sessions+being+logged",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "20-https.md",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "HTTPS and the trip across the network — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+https+trip+across+network",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "21-devtools.md",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Debugging with the tools you already have — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+debugging+tools+already+have",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "22-images-media.md",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Images: most of the bytes, most of the slowness — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+images+most+bytes+most+slowness",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "23",
       "title": "23-seo-metadata.md",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Metadata: how the page is described to machines — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+metadata+page+described+machines",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "25",
       "title": "25-modules.md",
       "kicker": "Chapter 25",
       "videos": [
        {
         "title": "Modules, and why the browser needs a build — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+modules+browser+needs+build",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "26",
       "title": "26-xss-csp.md",
       "kicker": "Chapter 26",
       "videos": [
        {
         "title": "Scripts you did not write — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+scripts+did+write",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "27",
       "title": "27-testing-the-page.md",
       "kicker": "Chapter 27",
       "videos": [
        {
         "title": "Testing a page without a framework — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+testing+page+without+framework",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "28",
       "title": "28-progressive-enhancement.md",
       "kicker": "Chapter 28",
       "videos": [
        {
         "title": "Progressive enhancement, and why it still matters — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+progressive+enhancement+still+matters",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "24",
       "title": "Elements, properties, and the checklist",
       "kicker": "Reference",
       "videos": [
        {
         "title": "Elements, properties, and the checklist — lecture (search: web fundamentals http)",
         "search": "https://www.youtube.com/results?search_query=web+fundamentals+http+elements+properties+checklist",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 27,
   "videos": 27,
   "embedded": 0,
   "files": {
    "book": "../build/fde-200/FDE-200-book.pdf",
    "labs": "../build/fde-200/FDE-200-labs.pdf",
    "answers": "../build/fde-200/FDE-200-answers.pdf",
    "pack": "../build/fde-200/FDE-200-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-205",
   "slug": "typescript-in-depth",
   "title": "TypeScript in Depth",
   "short": "TypeScript in Depth",
   "lede": "The type system as a specification language: assignability, narrowing, generics, modelling, declaration files, type-level computation and the migration that makes a JavaScript codebase strict without stopping work.",
   "term": 2,
   "term_name": "Software craft",
   "weeks": "24–27",
   "credits": 2,
   "pages": 90,
   "labs": 5,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "What the checker proves",
     "blurb": "Types are erased before your program runs, so their only job is to make the compiler say something true. Start with assignability, the single relation behind every error message.",
     "chapters": [
      {
       "n": "01",
       "title": "Why types, and what they actually check",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Why types, and what they actually check — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+types+they+check",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "Structural typing, and what is assignable",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Structural typing, and what is assignable — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+structural+typing+assignable",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Unions, narrowing, and exhaustive checks",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Unions, narrowing, and exhaustive checks — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+unions+narrowing+exhaustive+checks",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Types as design",
     "blurb": "A type is a claim about what a function accepts and returns. Generics and modelling turn that claim into an interface a team can rely on.",
     "chapters": [
      {
       "n": "04",
       "title": "Generics, inference, and constraints",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Generics, inference, and constraints — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+generics+inference+constraints",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "05",
       "title": "Modelling: illegal states and parsed values",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Modelling: illegal states and parsed values — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+modelling+illegal+states+parsed+values",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "Modules, declaration files, and the edges",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Modules, declaration files, and the edges — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+modules+declaration+files+edges",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "The whole language",
     "blurb": "The type level is a small functional language. Learn it well enough to read library types, then learn where to stop.",
     "chapters": [
      {
       "n": "07",
       "title": "Type-level programming, and when to stop",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Type-level programming, and when to stop — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+type+level+programming+stop",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "08",
       "title": "Classes, interfaces, and the runtime behind them",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Classes, interfaces, and the runtime behind them — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+classes+interfaces+runtime+behind+them",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "Async, promises, and errors as values",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Async, promises, and errors as values — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+async+promises+errors+values",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "10",
       "title": "Testing types, and the type-check in CI",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Testing types, and the type-check in CI — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+testing+types+type+check+ci",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Shipping it",
     "blurb": "Most TypeScript work is migration: an existing codebase, a deadline, and a compiler that is right about everything. Plus one tool built end to end.",
     "chapters": [
      {
       "n": "11",
       "title": "Migrating JavaScript to strict TypeScript",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Migrating JavaScript to strict TypeScript — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+migrating+javascript+strict+typescript",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "12",
       "title": "A typed CLI, end to end",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "A typed CLI, end to end — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+typed+cli+end+end",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "",
     "title": "Part Five — The type-level language",
     "blurb": "",
     "chapters": [
      {
       "n": "14",
       "title": "14-conditional-types.md",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Conditional types: types that choose — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+conditional+types+types+choose",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "15-mapped-types.md",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Mapped types: transforming shapes — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+mapped+types+transforming+shapes",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "16-template-literal-types.md",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Template literal types: strings as types — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+template+literal+types+strings+types",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "17-infer.md",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "`infer`: extracting what is already there — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+infer+extracting+already+there",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "18-variance.md",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Variance: why this function type does not fit — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+variance+function+type+fit",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "19-overloads.md",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Overloads, unions, and the right way to type a function — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+overloads+unions+right+way+type+function",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "20-satisfies.md",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "`as const`, `satisfies`, and keeping the literal — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+const+satisfies+keeping+literal",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "21-branded-types.md",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Branded types: making wrong IDs a compile error — lecture (search: typescript)",
         "search": "https://www.youtube.com/results?search_query=typescript+branded+types+making+wrong+ids+compile+error",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "Flags, utility types, and the checklist",
       "kicker": "Reference",
       "videos": [
        {
         "title": "TypeScript: the whole course, Matt Pocock (YouTube)",
         "search": "https://www.youtube.com/results?search_query=matt+pocock+typescript+course",
         "video_id": null,
         "note": "the best-paced modern coverage; watch the generics and narrowing sections twice"
        },
        {
         "title": "TypeScript's type system, explained from scratch",
         "search": "https://www.youtube.com/results?search_query=typescript+type+system+explained+from+scratch",
         "video_id": null,
         "note": "1 h; good for the assignability model in chapters 2–3"
        },
        {
         "title": "\"Type-level TypeScript\" talks by Gabriel Vergnaud",
         "search": "https://www.youtube.com/results?search_query=type-level+typescript+gabriel+vergnaud",
         "video_id": null,
         "note": "only after chapter 7; it will make sense then"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 21,
   "videos": 23,
   "embedded": 0,
   "files": {
    "book": "../build/fde-205/FDE-205-book.pdf",
    "labs": "../build/fde-205/FDE-205-labs.pdf",
    "answers": "../build/fde-205/FDE-205-answers.pdf",
    "pack": "../build/fde-205/FDE-205-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-210",
   "slug": "frontend-engineering",
   "title": "Frontend Engineering: React",
   "short": "Frontend Engineering",
   "lede": "React as a rendering model, not a bag of hooks: elements as descriptions, state as a snapshot, identity as the thing reconciliation preserves, effects as synchronisation, and a component tree you can change without fear.",
   "term": 2,
   "term_name": "Software craft",
   "weeks": "27–33",
   "credits": 4,
   "pages": 120,
   "labs": 8,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "Components",
     "blurb": "",
     "chapters": [
      {
       "n": "01",
       "title": "Why components, and what React actually promises",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Chapter 1 — Why components, and what React promises — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+1+components+react+promises",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "JSX, elements, and the render phase",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Chapter 2 — JSX, elements, and the render phase — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+2+jsx+elements+render+phase",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Props, children, and composition",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Chapter 3 — Props, children, and composition — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+3+props+children+composition",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "04",
       "title": "State is a snapshot, not a variable",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Chapter 4 — State is a snapshot, not a variable — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+4+state+snapshot+variable",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "State that survives",
     "blurb": "",
     "chapters": [
      {
       "n": "05",
       "title": "Derived state, reducers, and the single source of truth",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Chapter 5 — Derived state, reducers, and the single source of truth — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+5+derived+state+reducers+single+source+truth",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "Lists, keys, and why identity matters",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Chapter 6 — Lists, keys, and why identity matters — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+6+lists+keys+identity+matters",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "07",
       "title": "Forms: controlled, uncontrolled, and validated",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Chapter 7 — Forms: controlled, uncontrolled, and validated — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+7+forms+controlled+uncontrolled+validated",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Effects and data",
     "blurb": "",
     "chapters": [
      {
       "n": "08",
       "title": "Effects: synchronising with the outside world",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Chapter 8 — Effects: synchronising with the outside world — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+8+effects+synchronising+outside+world",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "Fetching, races, and cancellation",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Chapter 9 — Fetching, races, and cancellation — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+9+fetching+races+cancellation",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "10",
       "title": "Custom hooks and the rules behind the rules",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Chapter 10 — Custom hooks and the rules behind the rules — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+10+custom+hooks+rules+behind+rules",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "At scale",
     "blurb": "",
     "chapters": [
      {
       "n": "11",
       "title": "Context, prop drilling, and component structure",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Chapter 11 — Context, prop drilling, and component structure — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+11+context+prop+drilling+component+structure",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "12",
       "title": "Re-renders, memoisation, and measuring first",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Chapter 12 — Re-renders, memoisation, and measuring first — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+12+re+renders+memoisation+measuring+first",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "13",
       "title": "Testing behaviour, and the reference shelf",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Thinking in React (official docs walkthrough)",
         "search": "https://react.dev/learn/thinking-in-react",
         "video_id": null,
         "note": "The five-step method this book's structure follows"
        },
        {
         "title": "You Might Not Need an Effect",
         "search": "https://react.dev/learn/you-might-not-need-an-effect",
         "video_id": null,
         "note": "The single highest-value page in the React docs; read it twice"
        },
        {
         "title": "Keeping Components Pure",
         "search": "https://react.dev/learn/keeping-components-pure",
         "video_id": null,
         "note": "The render-phase rules, with the double-invocation reasoning"
        },
        {
         "title": "React DevTools Profiler tutorial",
         "search": "https://react.dev/learn/react-developer-tools",
         "video_id": null,
         "note": "How to record an interaction and read the flame graph"
        },
        {
         "title": "Testing Library: priority of queries",
         "search": "https://testing-library.com/docs/queries/about/#priority",
         "video_id": null,
         "note": "Why role-first is the default"
        }
       ]
      }
     ]
    },
    {
     "kicker": "",
     "title": "Part Five — The rest of the browser",
     "blurb": "",
     "chapters": [
      {
       "n": "14",
       "title": "14-routing.md",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Routing: the URL is the state — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+routing+url+state",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "15-server-state.md",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Server state is not client state — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+server+state+client+state",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "16-css-layout.md",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Layout: why it looks wrong — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+layout+looks+wrong",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "17-accessibility.md",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Accessibility: the parts that are actually required — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+accessibility+parts+required",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "18-i18n.md",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Dates, numbers, and the other half of the world — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+dates+numbers+other+half+world",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "19-browser-apis.md",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "What the browser already does — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+browser+already",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "20-build.md",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "The build: from source files to something a browser runs — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+build+source+files+something+browser+runs",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "21-design-systems.md",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "A component library that does not rot — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+component+library+rot",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "22-errors-and-offline.md",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "When things break: errors, boundaries, and no network — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+things+break+errors+boundaries+no+network",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "23",
       "title": "23-frontend-security.md",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "The browser is hostile ground — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+browser+hostile+ground",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "24",
       "title": "24-web-vitals.md",
       "kicker": "Chapter 24",
       "videos": [
        {
         "title": "Speed that users can feel — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+speed+users+can+feel",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "25",
       "title": "25-contracts.md",
       "kicker": "Chapter 25",
       "videos": [
        {
         "title": "The contract with the backend — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+contract+backend",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "26",
       "title": "26-realtime.md",
       "kicker": "Chapter 26",
       "videos": [
        {
         "title": "Realtime, without the chaos — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+realtime+without+chaos",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "27",
       "title": "27-data-tables.md",
       "kicker": "Chapter 27",
       "videos": [
        {
         "title": "Tables: the hardest ordinary component — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+tables+hardest+ordinary+component",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "28",
       "title": "28-motion.md",
       "kicker": "Chapter 28",
       "videos": [
        {
         "title": "Motion: the feedback layer — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+motion+feedback+layer",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "29",
       "title": "29-observability.md",
       "kicker": "Chapter 29",
       "videos": [
        {
         "title": "Knowing what the frontend is doing — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+knowing+frontend+doing",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "30",
       "title": "30-legacy-react.md",
       "kicker": "Chapter 30",
       "videos": [
        {
         "title": "Working in someone else's React — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+working+someone+else%27s+react",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "31",
       "title": "31-wizards.md",
       "kicker": "Chapter 31",
       "videos": [
        {
         "title": "Long forms: wizards, validation, and not losing work — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+long+forms+wizards+validation+losing+work",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "32",
       "title": "32-uploads.md",
       "kicker": "Chapter 32",
       "videos": [
        {
         "title": "Uploads: the flow that breaks on large files — lecture (search: frontend engineering react)",
         "search": "https://www.youtube.com/results?search_query=frontend+engineering+react+uploads+flow+breaks+large+files",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 32,
   "videos": 36,
   "embedded": 0,
   "files": {
    "book": "../build/fde-210/FDE-210-book.pdf",
    "labs": "../build/fde-210/FDE-210-labs.pdf",
    "answers": "../build/fde-210/FDE-210-answers.pdf",
    "pack": "../build/fde-210/FDE-210-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-215",
   "slug": "backend-engineering",
   "title": "Backend Engineering: FastAPI",
   "short": "Backend Engineering: FastAPI",
   "lede": "The server side of a deployed system: HTTP as a contract, routing and precedence, validation at the boundary, dependency graphs, error envelopes, cursors, auth, tests that mean something, and a service that stays up.",
   "term": 2,
   "term_name": "Software craft",
   "weeks": "30–37",
   "credits": 4,
   "pages": 120,
   "labs": 8,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The request",
     "blurb": "Before any code: what arrives, what leaves, and who decides. Then the smallest possible service, and the routing rules that make 404 and 405 mean different things.",
     "chapters": [
      {
       "n": "01",
       "title": "What a backend does, and what it owes",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "What a backend does, and what it owes — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+backend+owes",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "A first FastAPI service",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "A first FastAPI service — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+first+fastapi+service",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Routing, parameters, and precedence",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Routing, parameters, and precedence — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+routing+parameters+precedence",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "The contract",
     "blurb": "Validation, dependencies and errors are the three places a backend earns trust. Each has a shape a client can rely on and a failure mode that leaks.",
     "chapters": [
      {
       "n": "04",
       "title": "Validation at the boundary",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Validation at the boundary — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+validation+boundary",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "05",
       "title": "Dependencies, caching, and overrides",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Dependencies, caching, and overrides — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+dependencies+caching+overrides",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "Errors, status codes, and envelopes",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Errors, status codes, and envelopes — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+errors+status+codes+envelopes",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "State and identity",
     "blurb": "A server with no memory is easy. Add a database, a session, and a token, and every guarantee has to be re-earned under concurrency.",
     "chapters": [
      {
       "n": "07",
       "title": "Databases, sessions, and transactions",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Databases, sessions, and transactions — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+databases+sessions+transactions",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "08",
       "title": "Authentication and authorization",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Authentication and authorization — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+authentication+authorization",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "Pagination, filtering, and stable reads",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Pagination, filtering, and stable reads — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+pagination+filtering+stable+reads",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Shipping it",
     "blurb": "Tests, a published contract, and a process that survives a restart. This is the difference between a demo and a service.",
     "chapters": [
      {
       "n": "10",
       "title": "Testing a service",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Testing a service that has state — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+testing+service+has+state",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "11",
       "title": "OpenAPI and deployment",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "OpenAPI, config, and deployment — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+openapi+config+deployment",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Under load",
     "blurb": "The parts that only appear in production: the event loop, the queue, the cache, the pager, and the attacker.",
     "chapters": [
      {
       "n": "13",
       "title": "Async, blocking, and the event loop",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Async, blocking, and the one call that stops everything — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+async+blocking+call+stops+everything",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "Work that outlives the request",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Work that outlives the request — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+work+outlives+request",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Caching and invalidation",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Caching, and the two hard problems — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+caching+two+hard+problems",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Rate limits and quotas",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Rate limits, quotas, and being a good citizen — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+rate+limits+quotas+being+good+citizen",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "Logs, metrics, traces",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Logs, metrics, traces, and the request id — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+logs+metrics+traces+request+id",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "Files, streams, large payloads",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Files, streams, and payloads that do not fit in memory — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+files+streams+payloads+fit+memory",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "Real time: websockets",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Real time: websockets and their responsibilities — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+real+time+websockets+their+responsibilities",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "Making an endpoint fast",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Making an endpoint fast, in the right order — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+making+endpoint+fast+right+order",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "Hardening the defaults",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Hardening: the defaults that are wrong — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+hardening+defaults+wrong",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "Tenants: one service, many customers",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Tenants: one service, many customers — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+tenants+service+many+customers",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "23",
       "title": "Changing an API without breaking anyone",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Changing an API without breaking anyone — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+changing+api+without+breaking+anyone",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "24",
       "title": "Integrating with someone else's service",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Integrating with someone else's service — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+integrating+someone+else%27s+service",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "25",
       "title": "Debugging a service you cannot restart",
       "kicker": "Chapter 24",
       "videos": [
        {
         "title": "Debugging a service you cannot restart — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+debugging+service+cannot+restart",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "26",
       "title": "Status codes, headers, and the review checklist",
       "kicker": "Reference",
       "videos": [
        {
         "title": "Reference: status codes, headers, and the review checklist — lecture (search: backend engineering api)",
         "search": "https://www.youtube.com/results?search_query=backend+engineering+api+reference+status+codes+headers+review+checklist",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 25,
   "videos": 25,
   "embedded": 0,
   "files": {
    "book": "../build/fde-215/FDE-215-book.pdf",
    "labs": "../build/fde-215/FDE-215-labs.pdf",
    "answers": "../build/fde-215/FDE-215-answers.pdf",
    "pack": "../build/fde-215/FDE-215-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-220",
   "slug": "databases-and-sql",
   "title": "Databases & SQL",
   "short": "Databases & SQL",
   "lede": "The relational model as a set of guarantees: keys that cannot lie, queries you can reason about, indexes that earn their keep, transactions that survive a crash, and a schema you can still change in a year.",
   "term": 2,
   "term_name": "Software craft",
   "weeks": "33–38",
   "credits": 3,
   "pages": 110,
   "labs": 7,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The model",
     "blurb": "Why a table is not a spreadsheet, and what a key is for. Constraints are the cheapest correctness you will ever buy.",
     "chapters": [
      {
       "n": "01",
       "title": "A database is not a file",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Chapter 1 — A database is not a file — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+1+database+file",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "Tables, keys, and constraints",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Chapter 2 — Tables, keys, and constraints — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+2+tables+keys+constraints",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "The query",
     "blurb": "SQL reads like English and evaluates like algebra. Learn the logical order once and most query bugs explain themselves.",
     "chapters": [
      {
       "n": "03",
       "title": "SELECT, and the order it really runs in",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Chapter 3 — SELECT, and the order it really runs in — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+3+select+order+runs",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "04",
       "title": "Joins, and what they multiply",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Chapter 4 — Joins, and what they multiply — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+4+joins+they+multiply",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "05",
       "title": "Aggregation, grouping, and HAVING",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Chapter 5 — Aggregation, grouping, and HAVING — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+5+aggregation+grouping+having",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "Subqueries, CTEs, and set logic",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Chapter 6 — Subqueries, CTEs, and set logic — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+6+subqueries+ctes+set+logic",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "07",
       "title": "Window functions",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Chapter 7 — Window functions — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+7+window+functions",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "The machine",
     "blurb": "Storage, plans and concurrency. This is where a query that worked on 200 rows takes four seconds on two million.",
     "chapters": [
      {
       "n": "08",
       "title": "Indexes and the query planner",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Chapter 8 — Indexes and the query planner — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+8+indexes+query+planner",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "Transactions, isolation, and lost updates",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Chapter 9 — Transactions, isolation, and lost updates — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+9+transactions+isolation+lost+updates",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "The system",
     "blurb": "A schema lives for years and is read by code you have not written yet. Design it, migrate it, and call it from Python without an N+1.",
     "chapters": [
      {
       "n": "10",
       "title": "Schema design",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Chapter 10 — Schema design that survives change — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+10+schema+design+survives+change",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "11",
       "title": "Python and SQL",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Chapter 11 — Python, pooling, and the N+1 — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+11+python+pooling+n+1",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Keeping it alive",
     "blurb": "Plans, migrations, replicas, scale and the other databases — the part of SQL that is really operations.",
     "chapters": [
      {
       "n": "13",
       "title": "Reading a query plan",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Reading a query plan — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+reading+query+plan",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "Normal forms, and when to break them",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Normal forms, and when to break them — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+normal+forms+break+them",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Migrations without downtime",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Migrations without downtime — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+migrations+without+downtime",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Replicas, lag, and the read that lied",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Replicas, lag, and the read that lied — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+replicas+lag+read+lied",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "When one table gets too big",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "When one table gets too big — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+table+gets+too+big",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "The other databases",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "The other databases, and when they win — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+other+databases+they+win",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "Tables for questions",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Tables for questions, not for transactions — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+tables+questions+transactions",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "Patterns you write every week",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "The patterns you will write every week — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+patterns+will+write+every+week",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "Backups, restores, and the day it matters",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Backups, restores, and the day it matters — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+backups+restores+day+matters",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "23",
       "title": "Who can see what",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Who can see what — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+who+can+see",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "24",
       "title": "Types, time, and money",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Types, time, and money — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+types+time+money",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "25",
       "title": "Search inside the database",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Search inside the database — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+search+inside+database",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "26",
       "title": "Knowing what the database is doing",
       "kicker": "Chapter 24",
       "videos": [
        {
         "title": "Knowing what the database is doing — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+knowing+database+doing",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "27",
       "title": "Dialects, EXPLAIN, and the review checklist",
       "kicker": "Reference",
       "videos": [
        {
         "title": "Chapter 12 — Reference — lecture (search: databases sql)",
         "search": "https://www.youtube.com/results?search_query=databases+sql+12+reference",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 25,
   "videos": 25,
   "embedded": 0,
   "files": {
    "book": "../build/fde-220/FDE-220-book.pdf",
    "labs": "../build/fde-220/FDE-220-labs.pdf",
    "answers": "../build/fde-220/FDE-220-answers.pdf",
    "pack": "../build/fde-220/FDE-220-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-225",
   "slug": "testing-and-quality",
   "title": "Testing & Quality Engineering",
   "short": "Testing & Quality Engineering",
   "lede": "Tests as evidence: assertions that explain, doubles that do not lie, fixtures that do not drift, and the three numbers — coverage, mutation score, flake rate — that say whether a green build means anything.",
   "term": 2,
   "term_name": "Software craft",
   "weeks": "36–42",
   "credits": 3,
   "pages": 100,
   "labs": 6,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "What a test is for",
     "blurb": "Not proof, not ceremony: a claim about behaviour that costs less to run than the bug it prevents.",
     "chapters": [
      {
       "n": "01",
       "title": "What a test is for",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "\"Testing\" — a working engineer on why tests exist",
         "search": "https://www.youtube.com/results?search_query=why+do+we+write+tests+software+engineering",
         "video_id": null,
         "note": "25 minutes on the economics, not the syntax"
        }
       ]
      },
      {
       "n": "02",
       "title": "The shape of a suite",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "The shape of a suite — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+shape+suite",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Writing a test that can fail",
     "blurb": "Arrange, act, assert — and then the hard parts: a good failure message, an honest double, and a fixture that cannot drift.",
     "chapters": [
      {
       "n": "03",
       "title": "One reason to fail",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "\"How to write good tests\" — naming and structure walkthrough",
         "search": "https://www.youtube.com/results?search_query=how+to+write+good+unit+tests+naming+structure",
         "video_id": null,
         "note": "watch one worked example end to end"
        }
       ]
      },
      {
       "n": "04",
       "title": "Assertions that explain",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Assertions that explain — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+assertions+explain",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "05",
       "title": "Stubs, spies, fakes, and mocks",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "\"Test doubles\" — stubs, mocks, fakes explained with code",
         "search": "https://www.youtube.com/results?search_query=test+doubles+stubs+mocks+fakes+explained",
         "video_id": null,
         "note": "20 minutes; watch the fake example twice"
        }
       ]
      },
      {
       "n": "06",
       "title": "Fixtures, time, and randomness",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "\"Flaky tests\" — how to find and fix them",
         "search": "https://www.youtube.com/results?search_query=flaky+tests+how+to+fix",
         "video_id": null,
         "note": "30 minutes; the case studies are the value"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Judging the suite",
     "blurb": "Green is not a measurement. These three numbers are, and each one has a way of lying to you.",
     "chapters": [
      {
       "n": "07",
       "title": "Coverage and its lies",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "\"Coverage is not the goal\" — a talk on what coverage misses",
         "search": "https://www.youtube.com/results?search_query=code+coverage+is+not+testing+talk",
         "video_id": null,
         "note": "30 minutes; the demos are sobering"
        }
       ]
      },
      {
       "n": "08",
       "title": "Mutation testing",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "\"Mutation testing\" — a practical demo with mutmut",
         "search": "https://www.youtube.com/results?search_query=mutation+testing+python+mutmut+demo",
         "video_id": null,
         "note": "25 minutes; follow along on your own repo"
        }
       ]
      },
      {
       "n": "09",
       "title": "Flakiness and the reproducible bug",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "\"Flaky tests: causes and cures\" — a conference talk with real postmortems",
         "search": "https://www.youtube.com/results?search_query=flaky+tests+causes+and+cures+talk",
         "video_id": null,
         "note": "40 minutes; the taxonomy will look familiar"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "In the pipeline",
     "blurb": "A red build is a promise. Keep it, or nobody will believe the next one.",
     "chapters": [
      {
       "n": "10",
       "title": "The CI gate",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "\"CI/CD in 20 minutes\" — a GitHub Actions walkthrough",
         "search": "https://www.youtube.com/results?search_query=github+actions+ci+python+pytest+workflow",
         "video_id": null,
         "note": "build the pipeline alongside the video"
        }
       ]
      },
      {
       "n": "11",
       "title": "Testing across boundaries",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "\"Testing with real dependencies\" — containers and test isolation",
         "search": "https://www.youtube.com/results?search_query=testcontainers+python+pytest+integration+tests",
         "video_id": null,
         "note": "30 minutes; note the startup cost discussion"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Testing the rest of the system",
     "blurb": "Databases, contracts, load, browsers, attackers and code nobody understands — where the tests are harder and the bugs are worse.",
     "chapters": [
      {
       "n": "13",
       "title": "Properties instead of examples",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Properties instead of examples — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+properties+instead+examples",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "Contracts between systems",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Contracts: the tests that stop the integration breaking — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+contracts+tests+stop+integration+breaking",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Testing the database, not around it",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Testing the database, not around it — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+testing+database+around",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Load, stress, and the numbers that decide",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Load, stress, and the numbers that decide — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+load+stress+numbers+decide",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "End-to-end: few, slow, and worth it",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "End-to-end: few, slow, and worth it — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+end+end+few+slow+worth",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "Testing what an attacker will try",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Testing the things an attacker will try — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+testing+things+attacker+will+try",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "Test data",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Test data: the part nobody budgets for — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+test+data+part+nobody+budgets",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "Tests for code you did not write",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Tests for code you did not write — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+tests+code+did+write",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "Testing what happens at the same time",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Testing what happens at the same time — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+testing+happens+same+time",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "A strategy, not a pile of tests",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "A strategy, not a pile of tests — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+strategy+pile+tests",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "23",
       "title": "Testing a system that is not deterministic",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Testing a system that is not deterministic — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+testing+system+deterministic",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "24",
       "title": "From red test to root cause",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "From red test to root cause — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+red+test+root+cause",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "25",
       "title": "From the client's sentence to a test",
       "kicker": "Chapter 24",
       "videos": [
        {
         "title": "From the client's sentence to a passing test — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+client%27s+sentence+passing+test",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "26",
       "title": "Checklists and glossary",
       "kicker": "Reference",
       "videos": [
        {
         "title": "Checklists and glossary — lecture (search: software testing)",
         "search": "https://www.youtube.com/results?search_query=software+testing+checklists+glossary",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 25,
   "videos": 25,
   "embedded": 0,
   "files": {
    "book": "../build/fde-225/FDE-225-book.pdf",
    "labs": "../build/fde-225/FDE-225-labs.pdf",
    "exams": "../build/fde-225/FDE-225-exams.pdf",
    "answers": "../build/fde-225/FDE-225-answers.pdf",
    "pack": "../build/fde-225/FDE-225-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-230",
   "slug": "engineering-practice",
   "title": "Engineering Practice: review, CI, docs",
   "short": "Engineering Practice",
   "lede": "The work around the code: a diff a stranger can review, a pipeline that finishes before you lose interest, a release you can undo, and documentation that a client can act on at 2 a.m.",
   "term": 2,
   "term_name": "Software craft",
   "weeks": "38–42",
   "credits": 2,
   "pages": 80,
   "labs": 4,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The work around the code",
     "blurb": "Practice is what makes a change reviewable, reversible, and explainable — none of which the compiler checks.",
     "chapters": [
      {
       "n": "01",
       "title": "What engineering practice is",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "What engineering practice is — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+engineering+practice",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "The review as a design conversation",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "The review as a design conversation — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+review+design+conversation",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Reading a diff",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Reading a diff — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+reading+diff",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Change in small pieces",
     "blurb": "A commit is a promise about what changed and why. Most process failure is a broken promise at that scale.",
     "chapters": [
      {
       "n": "04",
       "title": "Small changes, trunk-based",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Small changes, trunk-based — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+small+changes+trunk+based",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "05",
       "title": "Commits, branches, history",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Commits, branches, history — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+commits+branches+history",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "The pipeline as a product",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "The pipeline as a product — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+pipeline+product",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Getting it live",
     "blurb": "The last mile is where trust is won: a build you can reproduce, a release you can name, and a rollback you have rehearsed.",
     "chapters": [
      {
       "n": "07",
       "title": "Builds, caches, artifacts",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Builds, caches, artifacts — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+builds+caches+artifacts",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "08",
       "title": "Release and rollback",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Release and rollback — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+release+rollback",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "Incidents and on-call",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Incidents and on-call — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+incidents+call",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Writing it down",
     "blurb": "Documentation is a deliverable, not a chore. These are the four documents a client will actually use.",
     "chapters": [
      {
       "n": "10",
       "title": "README, ADR, runbook",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "README, ADR, runbook — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+readme+adr+runbook",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "11",
       "title": "Handover and the demo",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Handover and the demo — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+handover+demo",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "The practice around the practice",
     "blurb": "Six chapters on the parts of engineering that happen between people: estimating honestly, releasing behind flags, seeing production, working in a customer's environment, paying down debt deliberately, and negotiating what you can actually deliver.",
     "chapters": [
      {
       "n": "12",
       "title": "Estimation, and the shape of a plan",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Estimation, and the shape of a plan — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+estimation+shape+plan",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "13",
       "title": "Feature flags and progressive delivery",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Feature flags and progressive delivery — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+feature+flags+progressive+delivery",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "Observability: logs, metrics, and traces",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Observability: logs, metrics, and traces — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+observability+logs+metrics+traces",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Working inside someone else's environment",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Working inside someone else's environment — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+working+inside+someone+else%27s+environment",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Technical debt as a budget",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Technical debt as a budget — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+technical+debt+budget",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "Saying no, and negotiating scope",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Saying no, and negotiating scope — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+saying+no+negotiating+scope",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "Debugging is a method, not a mood",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Debugging is a method, not a mood — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+debugging+method+mood",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "Changing things that other things depend on",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Changing things that other things depend on — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+changing+things+other+things+depend",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "Interfaces between teams",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Interfaces between teams — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+interfaces+between+teams",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "Done means something specific",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Done means something specific — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+done+means+something+specific",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Appendix",
     "title": "Reference",
     "blurb": "The checklists, in the order you will reach for them.",
     "chapters": [
      {
       "n": "22",
       "title": "Reference",
       "kicker": "Appendix A",
       "videos": [
        {
         "title": "Reference — lecture (search: software engineering practice)",
         "search": "https://www.youtube.com/results?search_query=software+engineering+practice+reference",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 22,
   "videos": 22,
   "embedded": 0,
   "files": {
    "book": "../build/fde-230/FDE-230-book.pdf",
    "labs": "../build/fde-230/FDE-230-labs.pdf",
    "exams": "../build/fde-230/FDE-230-exams.pdf",
    "answers": "../build/fde-230/FDE-230-answers.pdf",
    "pack": "../build/fde-230/FDE-230-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-240",
   "slug": "mathematics-ii",
   "title": "Mathematics II: probability and linear algebra",
   "short": "Mathematics II",
   "lede": "The two languages behind every model you will deploy: probability for uncertainty that does not lie, linear algebra for data as geometry — with the arithmetic done by hand before it is done by a library.",
   "term": 2,
   "term_name": "Software craft",
   "weeks": "28–42",
   "credits": 2,
   "pages": 90,
   "labs": 5,
   "kind": "maths",
   "parts": [
    {
     "kicker": "Part One",
     "title": "Probability",
     "blurb": "Uncertainty has rules. Learn them before you let a library apply them for you.",
     "chapters": [
      {
       "n": "01",
       "title": "Probability, counting, and the sample space",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Probability, counting, and the sample space — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+probability+counting+sample+space",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "02",
       "title": "Conditioning and Bayes",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Conditioning and Bayes — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+conditioning+bayes",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "03",
       "title": "Random variables",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Random variables — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+random+variables",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "04",
       "title": "Four distributions that do the work",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Four distributions that do the work — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+four+distributions+work",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Inference",
     "blurb": "From a sample to a claim, with an honest statement of how wrong the claim might be.",
     "chapters": [
      {
       "n": "05",
       "title": "Expectation and variance",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Expectation and variance — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+expectation+variance",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "06",
       "title": "Large numbers and the central limit",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Large numbers and the central limit — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+large+numbers+central+limit",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "07",
       "title": "Estimation and intervals",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Estimation and intervals — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+estimation+intervals",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Linear algebra",
     "blurb": "Vectors are data, matrices are transformations, and the interesting question is always which direction survives.",
     "chapters": [
      {
       "n": "08",
       "title": "Vectors, distance, projection",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Vectors, distance, projection — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+vectors+distance+projection",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "09",
       "title": "Matrices as transformations",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Matrices as transformations — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+matrices+transformations",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "10",
       "title": "Systems, rank, and inverses",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Systems, rank, and inverses — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+systems+rank+inverses",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Fitting",
     "blurb": "The mathematics of a line through data, and of the directions that matter most.",
     "chapters": [
      {
       "n": "11",
       "title": "Least squares and regression",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Least squares and regression — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+least+squares+regression",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "12",
       "title": "Eigenvalues, PCA, and a reference",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Eigenvalues, PCA, and a reference — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+eigenvalues+pca+reference",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Deciding with data",
     "blurb": "Simulation, tests, regression, optimisation, information and time — the arithmetic of an actual decision, done honestly and checked.",
     "chapters": [
      {
       "n": "13",
       "title": "Simulation: when the maths is too hard",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Simulation: when the maths is too hard, sample it — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+simulation+maths+too+hard+sample",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "14",
       "title": "Tests, errors, and decisions",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Tests, errors, and decisions — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+tests+errors+decisions",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "15",
       "title": "Regression with more than one cause",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Regression with more than one cause — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+regression+cause",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "16",
       "title": "Optimisation: the best you can afford",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Optimisation: finding the best you can afford — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+optimisation+finding+best+can+afford",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "17",
       "title": "Information, entropy, divergence",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Information: surprise, entropy, and divergence — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+information+surprise+entropy+divergence",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "18",
       "title": "Life in high dimensions",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Life in high dimensions — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+life+high+dimensions",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "19",
       "title": "Time series and the baseline",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Time series: trends, seasons, and the baseline — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+time+series+trends+seasons+baseline",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "20",
       "title": "Numbers that are not exact",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Computing with numbers that are not exact — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+computing+numbers+exact",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "21",
       "title": "Queues: the mathematics of waiting",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Queues: the mathematics of waiting — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+queues+mathematics+waiting",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "22",
       "title": "Graphs: systems as nodes and edges",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Graphs: systems as nodes and edges — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+graphs+systems+nodes+edges",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      },
      {
       "n": "23",
       "title": "Deciding under uncertainty",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Deciding under uncertainty — lecture (search: mathematics for machine learning)",
         "search": "https://www.youtube.com/results?search_query=mathematics+for+machine+learning+deciding+under+uncertainty",
         "video_id": null,
         "note": "watch at 1×, pause and reproduce every command or derivation on paper"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 23,
   "videos": 23,
   "embedded": 0,
   "files": {
    "book": "../build/fde-240/FDE-240-book.pdf",
    "labs": "../build/fde-240/FDE-240-labs.pdf",
    "exams": "../build/fde-240/FDE-240-exams.pdf",
    "answers": "../build/fde-240/FDE-240-answers.pdf",
    "pack": "../build/fde-240/FDE-240-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-300",
   "slug": "technical-communication",
   "title": "Technical Communication & Documentation",
   "short": "Technical Communication",
   "lede": "The documents a client inherits: a runbook that works at 3 a.m., a reference with the unhappy paths, a decision record that survives the next maintainer, and an incident update that replaces twenty questions.",
   "term": 3,
   "term_name": "Product and platform",
   "weeks": "43–45",
   "credits": 2,
   "pages": 80,
   "labs": 4,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The writing problem",
     "blurb": "Why the document is the deliverable, who actually reads it, and how to structure a page so a busy reader can act on it.",
     "chapters": [
      {
       "n": "01",
       "title": "Writing is engineering",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Documentation as an engineering artefact — specs, runbooks, and the cost of missing them (search: technical writing for engineers documentation)",
         "search": "https://www.youtube.com/results?search_query=technical+writing+for+engineers+documentation+runbooks",
         "video_id": null,
         "note": "write the four artefacts from memory afterwards"
        }
       ]
      },
      {
       "n": "02",
       "title": "Audience, context, and the lie of the general reader",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Writing for a specific reader — audience, register, and task-shaped docs (search: technical writing audience analysis documentation)",
         "search": "https://www.youtube.com/results?search_query=technical+writing+audience+analysis+reader+task+documentation",
         "video_id": null,
         "note": "write the four audiences from memory"
        }
       ]
      },
      {
       "n": "03",
       "title": "Structure: claim first, evidence after",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Inverted pyramid and BLUF writing for technical audiences (search: BLUF bottom line up front technical writing structure)",
         "search": "https://www.youtube.com/results?search_query=BLUF+bottom+line+up+front+technical+writing+structure",
         "video_id": null,
         "note": "restructure one paragraph live while watching"
        }
       ]
      },
      {
       "n": "04",
       "title": "Plain style, and the editing that produces it",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Plain English for technical writing — cutting nominalisations and hedging (search: plain English technical writing editing)",
         "search": "https://www.youtube.com/results?search_query=plain+english+technical+writing+editing+active+voice",
         "video_id": null,
         "note": "edit one of your own paragraphs while watching"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "The four artefacts",
     "blurb": "The runbook that works at 3 a.m., the reference with the unhappy paths, the decision record, and the update that replaces twenty questions.",
     "chapters": [
      {
       "n": "05",
       "title": "Runbooks: operating under pressure",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Writing runbooks that work during incidents (search: runbook writing SRE incident response)",
         "search": "https://www.youtube.com/results?search_query=runbook+writing+SRE+incident+response",
         "video_id": null,
         "note": "note the structure the speaker uses"
        }
       ]
      },
      {
       "n": "06",
       "title": "Reference and API documentation",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "API reference documentation that integrators actually use (search: API documentation best practices reference guide)",
         "search": "https://www.youtube.com/results?search_query=API+documentation+best+practices+error+codes+reference",
         "video_id": null,
         "note": "list the error codes you are missing"
        }
       ]
      },
      {
       "n": "07",
       "title": "Decision records and design documents",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Architecture decision records and lightweight design docs (search: architecture decision record ADR design doc review)",
         "search": "https://www.youtube.com/results?search_query=architecture+decision+record+ADR+design+document+review",
         "video_id": null,
         "note": "write one ADR while watching"
        }
       ]
      },
      {
       "n": "08",
       "title": "Incident communication",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Incident communication and status updates under pressure (search: incident communication status updates SRE)",
         "search": "https://www.youtube.com/results?search_query=incident+communication+status+updates+SRE+postmortem",
         "video_id": null,
         "note": "write the four-field template from memory"
        }
       ]
      },
      {
       "n": "09",
       "title": "Changelogs and release notes",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Writing changelogs and release notes developers and clients read (search: keep a changelog release notes best practices)",
         "search": "https://www.youtube.com/results?search_query=keep+a+changelog+release+notes+best+practices",
         "video_id": null,
         "note": "write one entry while watching"
        }
       ]
      },
      {
       "n": "10",
       "title": "READMEs and onboarding paths",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Writing READMEs and onboarding docs developers can follow (search: README best practices developer onboarding documentation)",
         "search": "https://www.youtube.com/results?search_query=README+best+practices+developer+onboarding+documentation",
         "video_id": null,
         "note": "note the quick-start structure"
        }
       ]
      },
      {
       "n": "11",
       "title": "Writing to the client",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Writing to stakeholders and clients clearly (search: client communication writing stakeholders bad news)",
         "search": "https://www.youtube.com/results?search_query=client+communication+writing+stakeholders+delivering+bad+news",
         "video_id": null,
         "note": "write the four templates from memory"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Explaining it out loud",
     "blurb": "Demos, talks, and the support writing that answers the same ten questions every month.",
     "chapters": [
      {
       "n": "12",
       "title": "Demos, talks, and teaching",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Giving technical demos and talks that persuade (search: technical demo presentation skills engineering)",
         "search": "https://www.youtube.com/results?search_query=technical+demo+presentation+skills+engineering+talk",
         "video_id": null,
         "note": "note how the speaker opens"
        }
       ]
      },
      {
       "n": "13",
       "title": "Support writing and knowledge bases",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Writing support content and knowledge base articles that deflect tickets (search: knowledge base article writing support documentation)",
         "search": "https://www.youtube.com/results?search_query=knowledge+base+article+writing+support+documentation+best+practices",
         "video_id": null,
         "note": "rewrite one article while watching"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Keeping it true",
     "blurb": "Ownership, review, docs-as-code, diagrams, executable checks, and the handover pack the client inherits.",
     "chapters": [
      {
       "n": "14",
       "title": "Review, and keeping documents true",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Documentation review, ownership, and docs that stay accurate (search: documentation maintenance review process ownership)",
         "search": "https://www.youtube.com/results?search_query=documentation+maintenance+review+process+ownership+stale+docs",
         "video_id": null,
         "note": "list the docs with no owner"
        }
       ]
      },
      {
       "n": "15",
       "title": "The documentation system",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Building a documentation system with docs-as-code (search: docs as code documentation system structure)",
         "search": "https://www.youtube.com/results?search_query=docs+as+code+documentation+system+structure+diataxis",
         "video_id": null,
         "note": "draw the decision table from memory"
        }
       ]
      },
      {
       "n": "16",
       "title": "Diagrams and visual explainers",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Architecture diagrams that communicate — C4 model and sequence diagrams (search: C4 model architecture diagrams communication)",
         "search": "https://www.youtube.com/results?search_query=C4+model+architecture+diagrams+sequence+diagram+best+practices",
         "video_id": null,
         "note": "sketch the four levels"
        }
       ]
      },
      {
       "n": "17",
       "title": "Documentation as a test, and the tooling to enforce it",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Testing documentation and docs CI pipelines (search: docs as code CI link checking documentation tests)",
         "search": "https://www.youtube.com/results?search_query=docs+as+code+CI+link+checking+documentation+tests",
         "video_id": null,
         "note": "list the checks you would add"
        }
       ]
      },
      {
       "n": "18",
       "title": "The handover pack",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Project handover and knowledge transfer that sticks (search: project handover documentation knowledge transfer)",
         "search": "https://www.youtube.com/results?search_query=project+handover+documentation+knowledge+transfer+checklist",
         "video_id": null,
         "note": "list the five artefacts"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 18,
   "videos": 18,
   "embedded": 0,
   "files": {
    "book": "../build/fde-300/FDE-300-book.pdf",
    "labs": "../build/fde-300/FDE-300-labs.pdf",
    "exams": "../build/fde-300/FDE-300-exams.pdf",
    "answers": "../build/fde-300/FDE-300-answers.pdf",
    "pack": "../build/fde-300/FDE-300-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-305",
   "slug": "integrations",
   "title": "Integrations: auth, webhooks, queues, third parties",
   "short": "Integrations",
   "lede": "The boundary is the product: OAuth and PKCE, signed webhooks that survive duplicates, retries that do not double-charge, queues that fail visibly, and a vendor outage you can explain at 3 a.m.",
   "term": 3,
   "term_name": "Product and platform",
   "weeks": "44–49",
   "credits": 3,
   "pages": 110,
   "labs": 6,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The boundary",
     "blurb": "What crosses it, and who proves identity.",
     "chapters": [
      {
       "n": "01",
       "title": "The integration surface",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "The integration surface — contracts, source of truth, and failure (search: api integration design patterns contract idempotency)",
         "search": "https://www.youtube.com/results?search_query=api+integration+design+patterns+contract+idempotency",
         "video_id": null,
         "note": "write the ten contract items"
        }
       ]
      },
      {
       "n": "02",
       "title": "Authentication: OAuth 2.0 and OIDC",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "OAuth 2.0 and OIDC — code flow, PKCE, tokens, and scopes (search: oauth 2.0 pkce authorization code flow explained oidc)",
         "search": "https://www.youtube.com/results?search_query=oauth+2.0+pkce+authorization+code+flow+explained+oidc",
         "video_id": null,
         "note": "explain why implicit is deprecated"
        }
       ]
      },
      {
       "n": "03",
       "title": "Authorization: scopes, roles, and least privilege",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Authorization — scopes, roles, tenancy, and least privilege (search: authorization rbac multi tenant api least privilege)",
         "search": "https://www.youtube.com/results?search_query=authorization+rbac+multi+tenant+api+least+privilege",
         "video_id": null,
         "note": "list the two permission layers"
        }
       ]
      },
      {
       "n": "04",
       "title": "Keys, secrets, and rotation",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Secrets and rotation — inventory, rotation, and compromise response (search: secret management rotation best practices api keys)",
         "search": "https://www.youtube.com/results?search_query=secret+management+rotation+best+practices+api+keys",
         "video_id": null,
         "note": "list the four inventory columns"
        }
       ]
      },
      {
       "n": "05",
       "title": "Data mapping and canonical models",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Data mapping — canonical models, money, time, and loss (search: api data mapping canonical model integration best practices)",
         "search": "https://www.youtube.com/results?search_query=api+data+mapping+canonical+model+integration+best+practices",
         "video_id": null,
         "note": "list five mapping rules"
        }
       ]
      },
      {
       "n": "06",
       "title": "Versioning and schema drift",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Versioning and schema drift — contracts, deprecation, and tolerance (search: api versioning deprecation strategy breaking changes)",
         "search": "https://www.youtube.com/results?search_query=api+versioning+deprecation+strategy+breaking+changes",
         "video_id": null,
         "note": "list three breaking changes"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Events and delivery",
     "blurb": "Webhooks, retries, and queues: at-least-once is a design constraint.",
     "chapters": [
      {
       "n": "07",
       "title": "Webhooks",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Webhooks — signatures, idempotency, and ordering (search: webhook signature verification idempotency retries best practices)",
         "search": "https://www.youtube.com/results?search_query=webhook+signature+verification+idempotency+retries+best+practices",
         "video_id": null,
         "note": "list the six steps"
        }
       ]
      },
      {
       "n": "08",
       "title": "Idempotency across systems",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Idempotency across systems — keys, natural keys, and workflows (search: idempotency key design distributed systems exactly once)",
         "search": "https://www.youtube.com/results?search_query=idempotency+key+design+distributed+systems+exactly+once",
         "video_id": null,
         "note": "explain the timeout-after-commit case"
        }
       ]
      },
      {
       "n": "09",
       "title": "Retries, timeouts, and backoff",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Retries and backoff — classification, jitter, and budgets (search: exponential backoff jitter retry budget best practices)",
         "search": "https://www.youtube.com/results?search_query=exponential+backoff+jitter+retry+budget+best+practices",
         "video_id": null,
         "note": "list the three failure kinds"
        }
       ]
      },
      {
       "n": "10",
       "title": "Queues and async work",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Queues and async work — visibility, dead letters, and ordering (search: message queue visibility timeout dead letter queue patterns)",
         "search": "https://www.youtube.com/results?search_query=message+queue+visibility+timeout+dead+letter+queue+patterns",
         "video_id": null,
         "note": "explain the visibility timeout"
        }
       ]
      },
      {
       "n": "11",
       "title": "The transactional outbox",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "The transactional outbox — atomic writes and the relay (search: transactional outbox pattern relay implementation)",
         "search": "https://www.youtube.com/results?search_query=transactional+outbox+pattern+relay+implementation",
         "video_id": null,
         "note": "draw the dual-write window"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "The other side",
     "blurb": "Vendors fail, limits bind, and someone must notice.",
     "chapters": [
      {
       "n": "12",
       "title": "Third-party failure",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Third-party failure — circuit breakers, fallbacks, and bulkheads (search: circuit breaker pattern fallback bulkhead resilience)",
         "search": "https://www.youtube.com/results?search_query=circuit+breaker+pattern+fallback+bulkhead+resilience",
         "video_id": null,
         "note": "draw the three breaker states"
        }
       ]
      },
      {
       "n": "13",
       "title": "Rate limits and quotas",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Rate limits and quotas — token buckets, headers, and fairness (search: api rate limiting token bucket client side backoff)",
         "search": "https://www.youtube.com/results?search_query=api+rate+limiting+token+bucket+client+side+backoff",
         "video_id": null,
         "note": "list four kinds of limit"
        }
       ]
      },
      {
       "n": "14",
       "title": "Bulkheads and isolation",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Bulkheads and isolation — pools, queues, and load shedding (search: bulkhead pattern isolation resilience microservices)",
         "search": "https://www.youtube.com/results?search_query=bulkhead+pattern+isolation+resilience+microservices",
         "video_id": null,
         "note": "list five shared resources"
        }
       ]
      },
      {
       "n": "15",
       "title": "Files, batches, and large payloads",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Files and batches — atomic placement, validation, and idempotency (search: file based integration csv sftp atomic checksum best practices)",
         "search": "https://www.youtube.com/results?search_query=file+based+integration+csv+sftp+atomic+checksum+best+practices",
         "video_id": null,
         "note": "list the contract items"
        }
       ]
      },
      {
       "n": "16",
       "title": "Polling, change feeds, and scheduled sync",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Polling and change feeds — cursors, overlap, and resync (search: api polling incremental sync cursor design)",
         "search": "https://www.youtube.com/results?search_query=api+polling+incremental+sync+cursor+design",
         "video_id": null,
         "note": "list four polling strategies"
        }
       ]
      },
      {
       "n": "17",
       "title": "Reconciliation and drift",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Reconciliation and drift — counts, keys, and material differences (search: data reconciliation drift integration report design)",
         "search": "https://www.youtube.com/results?search_query=data+reconciliation+drift+integration+report+design",
         "video_id": null,
         "note": "list three difference classes"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Operations",
     "blurb": "What you see, what you do at 3 a.m., and what you can prove.",
     "chapters": [
      {
       "n": "18",
       "title": "Observability for integrations",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Observability for integrations — correlation, queues, and business metrics (search: distributed tracing correlation id integration monitoring)",
         "search": "https://www.youtube.com/results?search_query=distributed+tracing+correlation+id+integration+monitoring",
         "video_id": null,
         "note": "list the four questions"
        }
       ]
      },
      {
       "n": "19",
       "title": "Alerting, on-call, and the integration incident",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Alerting and incident response for integrations (search: alerting best practices runbook incident response on call)",
         "search": "https://www.youtube.com/results?search_query=alerting+best+practices+runbook+incident+response+on+call",
         "video_id": null,
         "note": "list the four essential alerts"
        }
       ]
      },
      {
       "n": "20",
       "title": "Testing and failure injection",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Testing integrations — fakes, contract tests, and failure injection (search: integration testing webhooks contract tests failure injection)",
         "search": "https://www.youtube.com/results?search_query=integration+testing+webhooks+contract+tests+failure+injection",
         "video_id": null,
         "note": "list the six fake behaviours"
        }
       ]
      },
      {
       "n": "21",
       "title": "Sandboxes and test doubles",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Sandboxes and test doubles — fakes, fixtures, and what they prove (search: api sandbox testing fakes fixtures contract testing)",
         "search": "https://www.youtube.com/results?search_query=api+sandbox+testing+fakes+fixtures+contract+testing",
         "video_id": null,
         "note": "list three sandbox gaps"
        }
       ]
      },
      {
       "n": "22",
       "title": "Security and data protection",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Security at the boundary — least privilege, replay, and data protection (search: api security webhook signature replay attack data protection)",
         "search": "https://www.youtube.com/results?search_query=api+security+webhook+signature+replay+attack+data+protection",
         "video_id": null,
         "note": "list the four controls"
        }
       ]
      },
      {
       "n": "23",
       "title": "The integration runbook",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Runbooks that work — structure, decision trees, and drills (search: runbook best practices incident response playbook)",
         "search": "https://www.youtube.com/results?search_query=runbook+best+practices+incident+response+playbook",
         "video_id": null,
         "note": "list the nine sections"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Delivery",
     "blurb": "Cutover, contracts, and the handover.",
     "chapters": [
      {
       "n": "24",
       "title": "Migration and cutover",
       "kicker": "Chapter 24",
       "videos": [
        {
         "title": "Migration and cutover — gap risk, rehearsals, and rollback (search: data migration cutover plan rollback best practices)",
         "search": "https://www.youtube.com/results?search_query=data+migration+cutover+plan+rollback+best+practices",
         "video_id": null,
         "note": "list three migration types"
        }
       ]
      },
      {
       "n": "25",
       "title": "Vendor selection, contracts, and cost",
       "kicker": "Chapter 25",
       "videos": [
        {
         "title": "Vendor selection — API quality, contracts, and total cost (search: third party api vendor evaluation checklist integration cost)",
         "search": "https://www.youtube.com/results?search_query=third+party+api+vendor+evaluation+checklist+integration+cost",
         "video_id": null,
         "note": "list the seven questions"
        }
       ]
      },
      {
       "n": "26",
       "title": "Handover of an integration",
       "kicker": "Chapter 26",
       "videos": [
        {
         "title": "Handing over an integration — accounts, drills, and evidence (search: integration handover checklist documentation runbook)",
         "search": "https://www.youtube.com/results?search_query=integration+handover+checklist+documentation+runbook",
         "video_id": null,
         "note": "list the six documents"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Six",
     "title": "Beyond one boundary",
     "blurb": "Money, messages, long operations, and many parties.",
     "chapters": [
      {
       "n": "27",
       "title": "A patterns catalogue",
       "kicker": "Chapter 27",
       "videos": [
        {
         "title": "Integration patterns in one view — delivery, resilience, identity, data (search: enterprise integration patterns overview catalogue)",
         "search": "https://www.youtube.com/results?search_query=enterprise+integration+patterns+overview+catalogue",
         "video_id": null,
         "note": "list four delivery patterns"
        }
       ]
      },
      {
       "n": "28",
       "title": "Payments and financial integrations",
       "kicker": "Chapter 28",
       "videos": [
        {
         "title": "Payments — authorisation, capture, refunds, and webhooks (search: payment integration lifecycle authorization capture refund webhooks)",
         "search": "https://www.youtube.com/results?search_query=payment+integration+lifecycle+authorization+capture+refund+webhooks",
         "video_id": null,
         "note": "draw the five states"
        }
       ]
      },
      {
       "n": "29",
       "title": "Email, SMS, and messaging channels",
       "kicker": "Chapter 29",
       "videos": [
        {
         "title": "Email and SMS integration — deliverability, events, and consent (search: transactional email deliverability spf dkim dmarc webhooks)",
         "search": "https://www.youtube.com/results?search_query=transactional+email+deliverability+spf+dkim+dmarc+webhooks",
         "video_id": null,
         "note": "list three authentication records"
        }
       ]
      },
      {
       "n": "30",
       "title": "Long-running operations and status endpoints",
       "kicker": "Chapter 30",
       "videos": [
        {
         "title": "Long-running operations — 202, status, and cancellation (search: async rest api long running operation 202 status polling)",
         "search": "https://www.youtube.com/results?search_query=async+rest+api+long+running+operation+202+status+polling",
         "video_id": null,
         "note": "list the six states"
        }
       ]
      },
      {
       "n": "31",
       "title": "Many parties: hubs, marketplaces, and shared data",
       "kicker": "Chapter 31",
       "videos": [
        {
         "title": "Many-party integrations — hubs, ownership, and attribution (search: hub and spoke integration marketplace data ownership design)",
         "search": "https://www.youtube.com/results?search_query=hub+and+spoke+integration+marketplace+data+ownership+design",
         "video_id": null,
         "note": "list the four shapes"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 31,
   "videos": 31,
   "embedded": 0,
   "files": {
    "book": "../build/fde-305/FDE-305-book.pdf",
    "labs": "../build/fde-305/FDE-305-labs.pdf",
    "exams": "../build/fde-305/FDE-305-exams.pdf",
    "answers": "../build/fde-305/FDE-305-answers.pdf",
    "pack": "../build/fde-305/FDE-305-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-310",
   "slug": "accessibility-and-performance",
   "title": "Accessibility & Performance",
   "short": "Accessibility & Performance",
   "lede": "An interface is correct when a keyboard, a screen reader, a slow connection, and a mid-range phone can all complete the task — measured, budgeted, and enforced in CI.",
   "term": 3,
   "term_name": "Product and platform",
   "weeks": "47–50",
   "credits": 2,
   "pages": 80,
   "labs": 4,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "Accessible by construction",
     "blurb": "Correctness, semantics, keyboard and focus, contrast and text, forms and errors, motion and media.",
     "chapters": [
      {
       "n": "01",
       "title": "Accessibility is correctness",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Accessibility as correctness — WCAG, POUR, and the five common failures (search: web accessibility WCAG POUR principles introduction)",
         "search": "https://www.youtube.com/results?search_query=web+accessibility+WCAG+POUR+principles+introduction",
         "video_id": null,
         "note": "list the four principles and three levels from memory"
        }
       ]
      },
      {
       "n": "02",
       "title": "Semantics, the accessibility tree, and screen readers",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "The accessibility tree, semantics, and accessible names (search: accessibility tree screen reader semantics accessible name)",
         "search": "https://www.youtube.com/results?search_query=accessibility+tree+screen+reader+semantics+accessible+name",
         "video_id": null,
         "note": "list the name computation order"
        }
       ]
      },
      {
       "n": "03",
       "title": "Keyboard, focus, and the parts nobody tests",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Keyboard navigation and focus management for accessible components (search: keyboard accessibility focus management modal)",
         "search": "https://www.youtube.com/results?search_query=keyboard+accessibility+focus+management+modal+focus+trap",
         "video_id": null,
         "note": "implement the modal focus pattern"
        }
       ]
      },
      {
       "n": "04",
       "title": "Colour, contrast, and text",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Colour contrast, text spacing, and reflow in practice (search: WCAG contrast ratio text spacing reflow testing)",
         "search": "https://www.youtube.com/results?search_query=WCAG+contrast+ratio+text+spacing+reflow+zoom+testing",
         "video_id": null,
         "note": "compute three ratios by hand"
        }
       ]
      },
      {
       "n": "05",
       "title": "Forms and errors",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Accessible forms, labels, validation, and error summaries (search: accessible forms validation error messages screen reader)",
         "search": "https://www.youtube.com/results?search_query=accessible+forms+validation+error+messages+screen+reader",
         "video_id": null,
         "note": "wire one field's describedby by hand"
        }
       ]
      },
      {
       "n": "06",
       "title": "Motion, media, and documents",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Reduced motion, captions, and accessible documents (search: prefers-reduced-motion captions accessible PDF)",
         "search": "https://www.youtube.com/results?search_query=prefers-reduced-motion+captions+accessible+PDF+screen+reader",
         "video_id": null,
         "note": "add the reduced-motion rule to a real project"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Fast enough",
     "blurb": "Performance as UX, measurement and budgets, the critical path, JavaScript weight, assets, caching.",
     "chapters": [
      {
       "n": "07",
       "title": "Performance is user experience",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Core Web Vitals and performance as user experience (search: Core Web Vitals LCP INP CLS explained)",
         "search": "https://www.youtube.com/results?search_query=Core+Web+Vitals+LCP+INP+CLS+explained",
         "video_id": null,
         "note": "write the three thresholds from memory"
        }
       ]
      },
      {
       "n": "08",
       "title": "Measuring and setting budgets",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Performance budgets and automated regression gates (search: performance budget Lighthouse CI bundle size)",
         "search": "https://www.youtube.com/results?search_query=performance+budget+Lighthouse+CI+bundle+size+regression",
         "video_id": null,
         "note": "set one budget today"
        }
       ]
      },
      {
       "n": "09",
       "title": "The critical rendering path",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Critical rendering path, preload, and render-blocking resources (search: critical rendering path optimize web performance)",
         "search": "https://www.youtube.com/results?search_query=critical+rendering+path+optimize+render+blocking+preload",
         "video_id": null,
         "note": "trace one page's waterfall"
        }
       ]
      },
      {
       "n": "10",
       "title": "JavaScript weight, hydration, and interaction",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Reducing JavaScript and the cost of hydration (search: JavaScript bundle size hydration performance islands)",
         "search": "https://www.youtube.com/results?search_query=reduce+javascript+bundle+size+hydration+performance+islands",
         "video_id": null,
         "note": "list your five heaviest modules"
        }
       ]
      },
      {
       "n": "11",
       "title": "Images, fonts, and media",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Image optimisation and font loading for performance (search: responsive images srcset AVIF font subsetting preload)",
         "search": "https://www.youtube.com/results?search_query=responsive+images+srcset+AVIF+font+subsetting+preload+performance",
         "video_id": null,
         "note": "measure your largest image"
        }
       ]
      },
      {
       "n": "12",
       "title": "Caching and delivery",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "HTTP caching and CDN configuration for production (search: HTTP caching headers CDN cache control stale while revalidate)",
         "search": "https://www.youtube.com/results?search_query=HTTP+caching+headers+CDN+cache+control+stale+while+revalidate",
         "video_id": null,
         "note": "write the four header policies from memory"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Proof",
     "blurb": "Field data and real devices, auditing by hand and by tool, gates in CI, and conformance documents.",
     "chapters": [
      {
       "n": "13",
       "title": "Field data, low-end devices, and the rig that tells the truth",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Testing performance on low-end devices and field data collection (search: performance low-end Android device testing real user monitoring)",
         "search": "https://www.youtube.com/results?search_query=performance+low-end+android+device+testing+real+user+monitoring",
         "video_id": null,
         "note": "note the device profile the speaker uses"
        }
       ]
      },
      {
       "n": "14",
       "title": "Auditing and testing accessibility",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Auditing accessibility with axe and screen readers (search: accessibility audit axe-core screen reader testing manual)",
         "search": "https://www.youtube.com/results?search_query=accessibility+audit+axe-core+screen+reader+manual+testing",
         "video_id": null,
         "note": "run axe on one page today"
        }
       ]
      },
      {
       "n": "15",
       "title": "Regression gates",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Accessibility and performance CI gates that survive (search: axe CI bundle size budget lighthouse CI gates)",
         "search": "https://www.youtube.com/results?search_query=axe+CI+bundle+size+budget+lighthouse+CI+accessibility+gates",
         "video_id": null,
         "note": "add one gate today"
        }
       ]
      },
      {
       "n": "16",
       "title": "Statements, conformance reports, and procurement",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Writing accessibility statements and VPATs that hold up (search: accessibility statement VPAT ACR conformance report)",
         "search": "https://www.youtube.com/results?search_query=accessibility+statement+VPAT+ACR+conformance+report+WCAG",
         "video_id": null,
         "note": "draft one VPAT row per criterion"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Keeping it",
     "blurb": "Reviews that prevent defects, and the handover that makes the property survive the team.",
     "chapters": [
      {
       "n": "17",
       "title": "Reviewing designs and code",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Reviewing designs and PRs for accessibility and performance (search: accessibility design review checklist code review)",
         "search": "https://www.youtube.com/results?search_query=accessibility+design+review+checklist+code+review+frontend",
         "video_id": null,
         "note": "build the five-question checklist"
        }
       ]
      },
      {
       "n": "18",
       "title": "Handing over a fast, accessible product",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Sustaining accessibility and performance in a team (search: accessibility culture handover sustaining quality)",
         "search": "https://www.youtube.com/results?search_query=accessibility+culture+handover+sustaining+quality+engineering+team",
         "video_id": null,
         "note": "list the four things you would leave"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 18,
   "videos": 18,
   "embedded": 0,
   "files": {
    "book": "../build/fde-310/FDE-310-book.pdf",
    "labs": "../build/fde-310/FDE-310-labs.pdf",
    "exams": "../build/fde-310/FDE-310-exams.pdf",
    "answers": "../build/fde-310/FDE-310-answers.pdf",
    "pack": "../build/fde-310/FDE-310-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-315",
   "slug": "mobile-delivery",
   "title": "Mobile Delivery: React Native and Expo",
   "short": "Mobile Delivery",
   "lede": "An app that works on a train, survives a killed process, syncs without duplicates, and can be handed to a client's store account — built with Expo and measured on a mid-range phone.",
   "term": 3,
   "term_name": "Product and platform",
   "weeks": "50–55",
   "credits": 3,
   "pages": 100,
   "labs": 5,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The platform",
     "blurb": "What changes when the device is not yours.",
     "chapters": [
      {
       "n": "01",
       "title": "Mobile is a different product",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Mobile is a different product — constraints, native meaning, and choosing a surface (search: react native mobile app constraints offline first introduction)",
         "search": "https://www.youtube.com/results?search_query=react+native+mobile+app+constraints+offline+first+introduction",
         "video_id": null,
         "note": "write the seven promises from memory afterwards"
        }
       ]
      },
      {
       "n": "02",
       "title": "Expo and React Native",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Expo and React Native — project shape, versions, and the runtime model (search: expo react native tutorial project structure expo router)",
         "search": "https://www.youtube.com/results?search_query=expo+react+native+tutorial+project+structure+expo+router",
         "video_id": null,
         "note": "explain prebuild and expo install to someone else"
        }
       ]
      },
      {
       "n": "03",
       "title": "Screens, navigation, and deep links",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Navigation and deep links — stacks, universal links, and cold start (search: expo router deep linking universal links tutorial)",
         "search": "https://www.youtube.com/results?search_query=expo+router+deep+linking+universal+links+tutorial",
         "video_id": null,
         "note": "draw the cold start sequence"
        }
       ]
      },
      {
       "n": "04",
       "title": "Local state and persistence",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Local state and persistence — SQLite, query caches, and secure storage (search: expo sqlite async storage react native state management)",
         "search": "https://www.youtube.com/results?search_query=expo+sqlite+async+storage+react+native+state+management",
         "video_id": null,
         "note": "classify five values by lifetime"
        }
       ]
      },
      {
       "n": "05",
       "title": "Secure storage, sessions, and secrets",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Secure storage and sessions — keychain, refresh, and offline unlock (search: react native secure storage session refresh token tutorial)",
         "search": "https://www.youtube.com/results?search_query=react+native+secure+storage+session+refresh+token+tutorial",
         "video_id": null,
         "note": "explain the refresh stampede"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Working offline",
     "blurb": "The network is an optimisation; the outbox is the source of truth.",
     "chapters": [
      {
       "n": "06",
       "title": "The network is an optimisation",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "The network as an optimisation — local-first reads and request failures (search: offline first architecture mobile app local first data)",
         "search": "https://www.youtube.com/results?search_query=offline+first+architecture+mobile+app+local+first+data",
         "video_id": null,
         "note": "explain why reachability is only a hint"
        }
       ]
      },
      {
       "n": "07",
       "title": "The outbox",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "The outbox pattern — durability, ordering, and idempotency (search: transactional outbox pattern idempotency key explained)",
         "search": "https://www.youtube.com/results?search_query=transactional+outbox+pattern+idempotency+key+explained",
         "video_id": null,
         "note": "draw the save and drain sequence"
        }
       ]
      },
      {
       "n": "08",
       "title": "Idempotency",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Idempotency in practice — keys, retries, and duplicate prevention (search: idempotency key api design retries duplicates)",
         "search": "https://www.youtube.com/results?search_query=idempotency+key+api+design+retries+duplicates",
         "video_id": null,
         "note": "explain why the key is created on device"
        }
       ]
      },
      {
       "n": "09",
       "title": "Conflict and resolution",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Conflicts and resolution — versions, merges, and tombstones (search: offline first conflict resolution last write wins versioning)",
         "search": "https://www.youtube.com/results?search_query=offline+first+conflict+resolution+last+write+wins+versioning",
         "video_id": null,
         "note": "list the four policies"
        }
       ]
      },
      {
       "n": "10",
       "title": "Caching media and files",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Media and caching — variants, disk budgets, and offline capture (search: react native image caching disk cache expo file system)",
         "search": "https://www.youtube.com/results?search_query=react+native+image+caching+disk+cache+expo+file+system",
         "video_id": null,
         "note": "state the three image sizes"
        }
       ]
      },
      {
       "n": "11",
       "title": "Sync design",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Sync design — cursors, deltas, and resumable passes (search: mobile sync protocol delta sync cursor design)",
         "search": "https://www.youtube.com/results?search_query=mobile+sync+protocol+delta+sync+cursor+design",
         "video_id": null,
         "note": "write the four sync questions"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Reaching the user",
     "blurb": "Push, permissions, background limits, and honest states.",
     "chapters": [
      {
       "n": "12",
       "title": "Push notifications",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Push notifications — permissions, tokens, payloads, and taps (search: expo notifications push tokens android channels tutorial)",
         "search": "https://www.youtube.com/results?search_query=expo+notifications+push+tokens+android+channels+tutorial",
         "video_id": null,
         "note": "list the three tap states"
        }
       ]
      },
      {
       "n": "13",
       "title": "Permissions and refusal",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Permissions — prompts, refusal, and recovery on both platforms (search: react native permissions camera notifications best practices)",
         "search": "https://www.youtube.com/results?search_query=react+native+permissions+camera+notifications+best+practices",
         "video_id": null,
         "note": "list the fallbacks for three permissions"
        }
       ]
      },
      {
       "n": "14",
       "title": "Background work and its limits",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Background work — limits, budgets, and diagnostics (search: expo background task background fetch ios android limits)",
         "search": "https://www.youtube.com/results?search_query=expo+background+task+background+fetch+ios+android+limits",
         "video_id": null,
         "note": "list three things a background task must not do"
        }
       ]
      },
      {
       "n": "15",
       "title": "Offline UX: states, honesty, and trust",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Offline UX — stale data, pending writes, and honest errors (search: offline first ux design patterns pending state sync)",
         "search": "https://www.youtube.com/results?search_query=offline+first+ux+design+patterns+pending+state+sync",
         "video_id": null,
         "note": "write the five trust lines"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Fast and small",
     "blurb": "Frame budgets, lists, assets, and what users actually feel.",
     "chapters": [
      {
       "n": "16",
       "title": "The frame budget",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "The frame budget — rendering, layout, and measuring jank (search: react native performance profiling frame rate optimization)",
         "search": "https://www.youtube.com/results?search_query=react+native+performance+profiling+frame+rate+optimization",
         "video_id": null,
         "note": "state the 60 fps budget"
        }
       ]
      },
      {
       "n": "17",
       "title": "Lists and long content",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Lists and long content — virtualisation, memoisation, and pagination (search: react native flatlist performance optimization flashlist)",
         "search": "https://www.youtube.com/results?search_query=react+native+flatlist+performance+optimization+flashlist",
         "video_id": null,
         "note": "list the props that matter"
        }
       ]
      },
      {
       "n": "18",
       "title": "Images, fonts, and assets",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Images, fonts, and assets — bundle size and delivery (search: react native app size optimization images fonts hermes)",
         "search": "https://www.youtube.com/results?search_query=react+native+app+size+optimization+images+fonts+hermes",
         "video_id": null,
         "note": "state your bundle budget"
        }
       ]
      },
      {
       "n": "19",
       "title": "Startup, memory, and battery",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Startup, memory, and battery — measuring what users feel (search: react native app startup time memory profiling battery)",
         "search": "https://www.youtube.com/results?search_query=react+native+app+startup+time+memory+profiling+battery",
         "video_id": null,
         "note": "list the five startup causes"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Shipping",
     "blurb": "Builds, release trains, updates, and the tests that gate them.",
     "chapters": [
      {
       "n": "20",
       "title": "Builds, signing, and versioning",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Builds and versioning — build numbers, runtime versions, and signing (search: expo eas build versioning signing tutorial)",
         "search": "https://www.youtube.com/results?search_query=expo+eas+build+versioning+signing+tutorial",
         "video_id": null,
         "note": "explain marketing versus build number"
        }
       ]
      },
      {
       "n": "21",
       "title": "The release train",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "The release train — cadence, staging, and version gates (search: mobile app release process staged rollout version gate)",
         "search": "https://www.youtube.com/results?search_query=mobile+app+release+process+staged+rollout+version+gate",
         "video_id": null,
         "note": "write the halt thresholds"
        }
       ]
      },
      {
       "n": "22",
       "title": "Over-the-air updates and their limits",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Over-the-air updates — runtime versions, rollback, and limits (search: expo eas update runtime version rollback tutorial)",
         "search": "https://www.youtube.com/results?search_query=expo+eas+update+runtime+version+rollback+tutorial",
         "video_id": null,
         "note": "explain what cannot go OTA"
        }
       ]
      },
      {
       "n": "23",
       "title": "Testing the state matrix on real devices",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Testing the state matrix — sync tests, migrations, and real devices (search: react native testing offline sync sqlite migrations)",
         "search": "https://www.youtube.com/results?search_query=react+native+testing+offline+sync+sqlite+migrations",
         "video_id": null,
         "note": "write the five axes"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Six",
     "title": "The client",
     "blurb": "Review, observation, and the honest handover.",
     "chapters": [
      {
       "n": "24",
       "title": "Store review, privacy, and permission text",
       "kicker": "Chapter 24",
       "videos": [
        {
         "title": "Store review and privacy — declarations, permission text, and rejection causes (search: app store review guidelines privacy manifest rejection reasons)",
         "search": "https://www.youtube.com/results?search_query=app+store+review+guidelines+privacy+manifest+rejection+reasons",
         "video_id": null,
         "note": "list the seven common rejections"
        }
       ]
      },
      {
       "n": "25",
       "title": "Observability in the field",
       "kicker": "Chapter 25",
       "videos": [
        {
         "title": "Observability — crashes, sync metrics, and diagnostics screens (search: react native sentry crash reporting performance monitoring)",
         "search": "https://www.youtube.com/results?search_query=react+native+sentry+crash+reporting+performance+monitoring",
         "video_id": null,
         "note": "list three sync metrics"
        }
       ]
      },
      {
       "n": "26",
       "title": "Handover: accounts, artefacts, and drills",
       "kicker": "Chapter 26",
       "videos": [
        {
         "title": "Handover — accounts, artefacts, and drills (search: mobile app handover checklist accounts signing engineering)",
         "search": "https://www.youtube.com/results?search_query=mobile+app+handover+checklist+accounts+signing+engineering",
         "video_id": null,
         "note": "list the accounts the client must own"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 26,
   "videos": 26,
   "embedded": 0,
   "files": {
    "book": "../build/fde-315/FDE-315-book.pdf",
    "labs": "../build/fde-315/FDE-315-labs.pdf",
    "exams": "../build/fde-315/FDE-315-exams.pdf",
    "answers": "../build/fde-315/FDE-315-answers.pdf",
    "pack": "../build/fde-315/FDE-315-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-320",
   "slug": "system-design-i",
   "title": "System Design I",
   "short": "System Design I",
   "lede": "The five decisions behind every architecture, the API contract as a promise, the arithmetic of capacity, the consistency tier per data type, and the failure path nobody drew.",
   "term": 3,
   "term_name": "Product and platform",
   "weeks": "53–57",
   "credits": 3,
   "pages": 110,
   "labs": 5,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "Decisions and contracts",
     "blurb": "Requirements, numbers, and the promise to strangers.",
     "chapters": [
      {
       "n": "01",
       "title": "Design is a stack of decisions",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Design as a stack of decisions — requirements, truth, and growth (search: system design fundamentals requirements tradeoffs architecture decisions)",
         "search": "https://www.youtube.com/results?search_query=system+design+fundamentals+requirements+tradeoffs+architecture+decisions",
         "video_id": null,
         "note": "write the five questions from memory"
        }
       ]
      },
      {
       "n": "02",
       "title": "Requirements and numbers",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Requirements and numbers — flows, budgets, and constraints (search: system design requirements non functional latency budget)",
         "search": "https://www.youtube.com/results?search_query=system+design+requirements+non+functional+latency+budget",
         "video_id": null,
         "note": "write the four requirement kinds"
        }
       ]
      },
      {
       "n": "03",
       "title": "Back-of-envelope arithmetic",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Back-of-envelope estimation — QPS, storage, and bandwidth (search: system design back of envelope estimation qps storage)",
         "search": "https://www.youtube.com/results?search_query=system+design+back+of+envelope+estimation+qps+storage",
         "video_id": null,
         "note": "memorise three constants"
        }
       ]
      },
      {
       "n": "04",
       "title": "API contracts",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "API contracts — resources, errors, pagination, and versioning (search: rest api design best practices error handling pagination)",
         "search": "https://www.youtube.com/results?search_query=rest+api+design+best+practices+error+handling+pagination",
         "video_id": null,
         "note": "list the contract sections"
        }
       ]
      },
      {
       "n": "05",
       "title": "Idempotency and batch contracts",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Idempotency and batch contracts — keys, partial success, and versions (search: api idempotency key batch endpoint partial success design)",
         "search": "https://www.youtube.com/results?search_query=api+idempotency+key+batch+endpoint+partial+success+design",
         "video_id": null,
         "note": "list the five server obligations"
        }
       ]
      },
      {
       "n": "06",
       "title": "Versioning and evolution",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "API versioning and evolution — additive change and deprecation (search: api versioning strategy deprecation backward compatibility)",
         "search": "https://www.youtube.com/results?search_query=api+versioning+strategy+deprecation+backward+compatibility",
         "video_id": null,
         "note": "list three breaking changes"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Sizing and latency",
     "blurb": "Arithmetic, queueing, and what a user actually waits for.",
     "chapters": [
      {
       "n": "07",
       "title": "Capacity: QPS, storage, and the working set",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Capacity planning — QPS, storage, and bottlenecks (search: capacity planning system design qps storage working set)",
         "search": "https://www.youtube.com/results?search_query=capacity+planning+system+design+qps+storage+working+set",
         "video_id": null,
         "note": "compute your peak rps"
        }
       ]
      },
      {
       "n": "08",
       "title": "Queueing and Little's law",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Queueing theory for engineers — Little's law and utilisation (search: little's law queueing theory latency utilization system design)",
         "search": "https://www.youtube.com/results?search_query=little%27s+law+queueing+theory+latency+utilization+system+design",
         "video_id": null,
         "note": "state the equation"
        }
       ]
      },
      {
       "n": "09",
       "title": "Latency budgets and percentiles",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Latency budgets and percentiles — tails, budgets, and load (search: percentile latency p95 p99 tail latency budget)",
         "search": "https://www.youtube.com/results?search_query=percentile+latency+p95+p99+tail+latency+budget",
         "video_id": null,
         "note": "explain why the average lies"
        }
       ]
      },
      {
       "n": "10",
       "title": "Load testing that reports a number",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Load testing — traffic mix, the knee, and honest reports (search: load testing methodology k6 throughput latency knee)",
         "search": "https://www.youtube.com/results?search_query=load+testing+methodology+k6+throughput+latency+knee",
         "video_id": null,
         "note": "list the test types"
        }
       ]
      },
      {
       "n": "11",
       "title": "Caching: layers, invalidation, and hit rates",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Caching — layers, invalidation, and stampedes (search: caching strategies invalidation cache stampede ttl)",
         "search": "https://www.youtube.com/results?search_query=caching+strategies+invalidation+cache+stampede+ttl",
         "video_id": null,
         "note": "list the five layers"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "State",
     "blurb": "What a reader is allowed to see, and what the database actually promises.",
     "chapters": [
      {
       "n": "12",
       "title": "Consistency per operation",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Consistency per operation — the ladder and read-your-writes (search: consistency models read your writes linearizable eventual consistency)",
         "search": "https://www.youtube.com/results?search_query=consistency+models+read+your+writes+linearizable+eventual+consistency",
         "video_id": null,
         "note": "list the ladder"
        }
       ]
      },
      {
       "n": "13",
       "title": "Replication, lag, and read routing",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Replication and lag — read routing and failover (search: database replication lag read replica failover design)",
         "search": "https://www.youtube.com/results?search_query=database+replication+lag+read+replica+failover+design",
         "video_id": null,
         "note": "explain synchronous replication"
        }
       ]
      },
      {
       "n": "14",
       "title": "Transactions, isolation, and anomalies",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Transactions and isolation — anomalies and fixes (search: database isolation levels anomalies lost update write skew)",
         "search": "https://www.youtube.com/results?search_query=database+isolation+levels+anomalies+lost+update+write+skew",
         "video_id": null,
         "note": "list the anomalies"
        }
       ]
      },
      {
       "n": "15",
       "title": "Sagas and the outbox",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Sagas and the outbox — compensation and idempotent steps (search: saga pattern orchestration compensation microservices)",
         "search": "https://www.youtube.com/results?search_query=saga+pattern+orchestration+compensation+microservices",
         "video_id": null,
         "note": "list three compensations"
        }
       ]
      },
      {
       "n": "16",
       "title": "Indexes and query shape",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Indexes and query shape — composite order and plans (search: sql index design composite keyset pagination explain analyze)",
         "search": "https://www.youtube.com/results?search_query=sql+index+design+composite+keyset+pagination+explain+analyze",
         "video_id": null,
         "note": "read one plan"
        }
       ]
      },
      {
       "n": "17",
       "title": "Identity, time, and enums",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Identity and time in data modelling — UUIDs, UTC, and state machines (search: uuid v7 database id design timestamptz state machine)",
         "search": "https://www.youtube.com/results?search_query=uuid+v7+database+id+design+timestamptz+state+machine",
         "video_id": null,
         "note": "list three time bugs"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Failure",
     "blurb": "What the user sees while it breaks.",
     "chapters": [
      {
       "n": "18",
       "title": "Failure modes",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Failure modes — cascades, retries, and metastable states (search: cascading failures retry storm metastable failure patterns)",
         "search": "https://www.youtube.com/results?search_query=cascading+failures+retry+storm+metastable+failure+patterns",
         "video_id": null,
         "note": "list five failure modes"
        }
       ]
      },
      {
       "n": "19",
       "title": "Resilience patterns and their cost",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Resilience patterns and their costs (search: resilience patterns timeout retry circuit breaker bulkhead tradeoffs)",
         "search": "https://www.youtube.com/results?search_query=resilience+patterns+timeout+retry+circuit+breaker+bulkhead+tradeoffs",
         "video_id": null,
         "note": "list the seven patterns"
        }
       ]
      },
      {
       "n": "20",
       "title": "Multi-region and disaster recovery",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Multi-region and disaster recovery — RPO, RTO, and drills (search: disaster recovery rpo rto multi region architecture)",
         "search": "https://www.youtube.com/results?search_query=disaster+recovery+rpo+rto+multi+region+architecture",
         "video_id": null,
         "note": "define RPO and RTO"
        }
       ]
      },
      {
       "n": "21",
       "title": "Queues, backpressure, and the async backlog",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Queues and backpressure — depth, age, and draining (search: backpressure queue backlog metrics priority lanes)",
         "search": "https://www.youtube.com/results?search_query=backpressure+queue+backlog+metrics+priority+lanes",
         "video_id": null,
         "note": "explain age versus depth"
        }
       ]
      },
      {
       "n": "22",
       "title": "SLOs, SLIs, and error budgets",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "SLOs and error budgets — SLIs, targets, and burn rates (search: slo sli error budget burn rate alerting)",
         "search": "https://www.youtube.com/results?search_query=slo+sli+error+budget+burn+rate+alerting",
         "video_id": null,
         "note": "convert 99.9% to minutes"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Growth",
     "blurb": "Scaling, derived data, migrations, and the bill.",
     "chapters": [
      {
       "n": "23",
       "title": "Scaling reads and writes",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Scaling reads and writes — replicas, partitioning, sharding (search: scaling database reads writes partitioning sharding)",
         "search": "https://www.youtube.com/results?search_query=scaling+database+reads+writes+partitioning+sharding",
         "video_id": null,
         "note": "list the order of attempts"
        }
       ]
      },
      {
       "n": "24",
       "title": "Search, feeds, and derived data",
       "kicker": "Chapter 24",
       "videos": [
        {
         "title": "Search and feeds — derived data, lag, and rebuilds (search: search index pipeline fan out feed architecture derived data)",
         "search": "https://www.youtube.com/results?search_query=search+index+pipeline+fan+out+feed+architecture+derived+data",
         "video_id": null,
         "note": "explain fan-out on write"
        }
       ]
      },
      {
       "n": "25",
       "title": "Files and blob architecture",
       "kicker": "Chapter 25",
       "videos": [
        {
         "title": "File and blob architecture — signed URLs and validation (search: object storage signed url upload validation architecture)",
         "search": "https://www.youtube.com/results?search_query=object+storage+signed+url+upload+validation+architecture",
         "video_id": null,
         "note": "draw the upload path"
        }
       ]
      },
      {
       "n": "26",
       "title": "Migrations at scale, with zero downtime",
       "kicker": "Chapter 26",
       "videos": [
        {
         "title": "Zero-downtime migrations — expand, contract, and backfills (search: zero downtime database migration expand contract backfill)",
         "search": "https://www.youtube.com/results?search_query=zero+downtime+database+migration+expand+contract+backfill",
         "video_id": null,
         "note": "draw the four deploys"
        }
       ]
      },
      {
       "n": "27",
       "title": "Cost as a design constraint",
       "kicker": "Chapter 27",
       "videos": [
        {
         "title": "Cost as a design constraint — drivers and unit economics (search: cloud cost optimization architecture unit economics)",
         "search": "https://www.youtube.com/results?search_query=cloud+cost+optimization+architecture+unit+economics",
         "video_id": null,
         "note": "list the four drivers"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Six",
     "title": "The review",
     "blurb": "How to argue, decide, and be assessed.",
     "chapters": [
      {
       "n": "28",
       "title": "Trade-offs and decision records",
       "kicker": "Chapter 28",
       "videos": [
        {
         "title": "Trade-offs and decision records — ADRs that survive (search: architecture decision record adr tradeoffs)",
         "search": "https://www.youtube.com/results?search_query=architecture+decision+record+adr+tradeoffs",
         "video_id": null,
         "note": "write the record format"
        }
       ]
      },
      {
       "n": "29",
       "title": "The design review",
       "kicker": "Chapter 29",
       "videos": [
        {
         "title": "Running a design review — questions that find failures (search: system design review questions checklist architecture)",
         "search": "https://www.youtube.com/results?search_query=system+design+review+questions+checklist+architecture",
         "video_id": null,
         "note": "learn the sequence"
        }
       ]
      },
      {
       "n": "30",
       "title": "The 45-minute design interview",
       "kicker": "Chapter 30",
       "videos": [
        {
         "title": "The system design interview — structure and trade-offs (search: system design interview structure 45 minutes tradeoffs)",
         "search": "https://www.youtube.com/results?search_query=system+design+interview+structure+45+minutes+tradeoffs",
         "video_id": null,
         "note": "write the opening script"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 30,
   "videos": 30,
   "embedded": 0,
   "files": {
    "book": "../build/fde-320/FDE-320-book.pdf",
    "labs": "../build/fde-320/FDE-320-labs.pdf",
    "exams": "../build/fde-320/FDE-320-exams.pdf",
    "answers": "../build/fde-320/FDE-320-answers.pdf",
    "pack": "../build/fde-320/FDE-320-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-325",
   "slug": "product-discovery",
   "title": "Product Discovery & Scoping",
   "short": "Product Discovery",
   "lede": "Discovery as risk reduction: interviews that do not lead, a problem statement with a cost, assumptions ranked and tested cheaply, prioritisation you can argue with, and stories that survive a second engineer.",
   "term": 3,
   "term_name": "Product and platform",
   "weeks": "56–60",
   "credits": 3,
   "pages": 90,
   "labs": 4,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "Understanding the problem",
     "blurb": "Risks, interviews, and the statement that can be wrong.",
     "chapters": [
      {
       "n": "01",
       "title": "Discovery is risk reduction",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Discovery as risk reduction — the four risks and the cost of being wrong (search: product discovery Marty Cagan four risks)",
         "search": "https://www.youtube.com/results?search_query=product+discovery+four+risks+desirability+viability+feasibility+usability",
         "video_id": null,
         "note": "take notes as a risk table, not as prose"
        }
       ]
      },
      {
       "n": "02",
       "title": "Interviews that don't lead",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "The Mom Test — asking about past behaviour instead of opinions (search: Rob Fitzpatrick The Mom Test talk)",
         "search": "https://www.youtube.com/results?search_query=rob+fitzpatrick+mom+test+interview+past+behaviour",
         "video_id": null,
         "note": "listen for the three rules and write them from memory afterwards"
        }
       ]
      },
      {
       "n": "03",
       "title": "Jobs, pains, and problem statements",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Jobs to be done — the switch and the four forces (search: Clayton Christensen jobs to be done talk)",
         "search": "https://www.youtube.com/results?search_query=jobs+to+be+done+christensen+switch+four+forces+progress",
         "video_id": null,
         "note": "write the four forces for your own case as you watch"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Evidence from the field",
     "blurb": "Watching the work, and turning notes into findings.",
     "chapters": [
      {
       "n": "04",
       "title": "Contextual inquiry",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Contextual inquiry — master and apprentice model of field research (search: contextual inquiry UX research method)",
         "search": "https://www.youtube.com/results?search_query=contextual+inquiry+master+apprentice+field+research+UX",
         "video_id": null,
         "note": "write the four principles down before the video ends"
        }
       ]
      },
      {
       "n": "05",
       "title": "From notes to findings",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Qualitative coding and thematic analysis — from raw notes to defensible themes (search: thematic analysis Braun Clarke coding qualitative research)",
         "search": "https://www.youtube.com/results?search_query=thematic+analysis+braun+clarke+coding+qualitative+research",
         "video_id": null,
         "note": "code three notes along with the video"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Testing and choosing",
     "blurb": "Assumptions, cheap tests, and the cost of doing it first.",
     "chapters": [
      {
       "n": "06",
       "title": "Assumptions and experiments",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Assumption mapping and cheap experiments — from belief to testable claim (search: David Bland testing business ideas assumption mapping)",
         "search": "https://www.youtube.com/results?search_query=david+bland+testing+business+ideas+assumption+mapping+experiment",
         "video_id": null,
         "note": "draw the impact-uncertainty grid as you watch"
        }
       ]
      },
      {
       "n": "07",
       "title": "Prototypes and cheap tests",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Prototyping to answer questions — fidelity, fidelity traps, and task testing (search: UX prototype fidelity usability test five users)",
         "search": "https://www.youtube.com/results?search_query=prototype+fidelity+usability+test+five+users+nielsen",
         "video_id": null,
         "note": "note the five-user rule and where it does not apply"
        }
       ]
      },
      {
       "n": "08",
       "title": "Prioritisation",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Cost of delay and CD3 — sequencing under a constraint (search: Joshua Arnold cost of delay CD3 prioritisation)",
         "search": "https://www.youtube.com/results?search_query=joshua+arnold+cost+of+delay+cd3+prioritisation",
         "video_id": null,
         "note": "classify your own backlog into the four urgency shapes"
        }
       ]
      },
      {
       "n": "09",
       "title": "Scoping and slicing",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Vertical slices and the walking skeleton — delivering a releasable increment (search: walking skeleton vertical slice agile delivery)",
         "search": "https://www.youtube.com/results?search_query=walking+skeleton+vertical+slice+incremental+delivery",
         "video_id": null,
         "note": "draw your own skeleton end to end"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Turning it into work",
     "blurb": "Requirements, rooms, and the handoff.",
     "chapters": [
      {
       "n": "10",
       "title": "Requirements that survive contact",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Behaviour-driven requirements — scenarios, edge cases, and executable examples (search: BDD given when then acceptance criteria examples)",
         "search": "https://www.youtube.com/results?search_query=BDD+given+when+then+acceptance+criteria+edge+cases",
         "video_id": null,
         "note": "write the six edges for an example the speaker gives"
        }
       ]
      },
      {
       "n": "11",
       "title": "Workshops and stakeholders",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "Facilitating decisions — divergence, convergence, and handling the HiPPO (search: workshop facilitation techniques decision making divergence convergence)",
         "search": "https://www.youtube.com/results?search_query=workshop+facilitation+divergence+convergence+hippo+decision+making",
         "video_id": null,
         "note": "write the sequence you would use for a scope workshop"
        }
       ]
      },
      {
       "n": "12",
       "title": "From discovery to delivery",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Continuous discovery in delivery — weekly touchpoints and instrumented releases (search: continuous discovery habits Teresa Torres interview weekly)",
         "search": "https://www.youtube.com/results?search_query=continuous+discovery+habits+teresa+torres+weekly+customer+interview",
         "video_id": null,
         "note": "write the smallest loop you could run in two hours a week"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "The customer's real world",
     "blurb": "Live systems, inherited contracts, and the report that decides.",
     "chapters": [
      {
       "n": "13",
       "title": "Discovery on a live system",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Legacy system discovery — reading schemas, tracing integrations, and finding the real system of record (search: legacy system modernization discovery data mapping)",
         "search": "https://www.youtube.com/results?search_query=legacy+system+modernisation+discovery+data+mapping+dependencies",
         "video_id": null,
         "note": "draw the systems-of-record map for the example"
        }
       ]
      },
      {
       "n": "14",
       "title": "The discovery report",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "Writing the discovery readout — structuring findings so a decision gets made (search: discovery report presentation stakeholder readout)",
         "search": "https://www.youtube.com/results?search_query=discovery+readout+report+stakeholders+findings+recommendation",
         "video_id": null,
         "note": "note the structure the speaker uses versus this chapter"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Six",
     "title": "Discovery in practice",
     "blurb": "Compliance, value, AI, the ten-day shape, and the decision to walk away.",
     "chapters": [
      {
       "n": "15",
       "title": "Regulatory and compliance discovery",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Privacy by design — data minimisation, retention, and DPIAs for engineers (search: GDPR privacy by design engineering DPIA)",
         "search": "https://www.youtube.com/results?search_query=GDPR+privacy+by+design+engineering+DPIA+data+minimisation",
         "video_id": null,
         "note": "list the fields you could delete from your design"
        }
       ]
      },
      {
       "n": "16",
       "title": "Value and willingness to pay",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Willingness to pay — pricing discovery and commitment-based validation (search: willingness to pay pricing discovery customer development)",
         "search": "https://www.youtube.com/results?search_query=willingness+to+pay+pricing+discovery+customer+development+commitment",
         "video_id": null,
         "note": "write the displacement question for your own case"
        }
       ]
      },
      {
       "n": "17",
       "title": "Discovery for AI features",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Evaluating LLM features — eval sets, baselines, and error costs (search: LLM evaluation production evals baseline)",
         "search": "https://www.youtube.com/results?search_query=LLM+evaluation+production+evals+baseline+error+analysis",
         "video_id": null,
         "note": "write the confusion matrix for an example as you watch"
        }
       ]
      },
      {
       "n": "18",
       "title": "Personas, maps, and blueprints",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "Service blueprints — front stage, back stage, and failure points (search: service blueprint UX front stage back stage)",
         "search": "https://www.youtube.com/results?search_query=service+blueprint+UX+front+stage+back+stage+failure+points",
         "video_id": null,
         "note": "draw the blueprint rows from the example"
        }
       ]
      },
      {
       "n": "19",
       "title": "The two-week sprint",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Structuring a discovery sprint — two weeks from question to decision (search: discovery sprint two week process product)",
         "search": "https://www.youtube.com/results?search_query=discovery+sprint+two+weeks+process+product+decision",
         "video_id": null,
         "note": "schedule your own ten days as you watch"
        }
       ]
      },
      {
       "n": "20",
       "title": "Anti-patterns and go/no-go",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "Consultant red flags and qualifying engagements — when to walk away (search: consulting red flags qualifying clients bad projects)",
         "search": "https://www.youtube.com/results?search_query=consulting+red+flags+qualifying+clients+bad+projects",
         "video_id": null,
         "note": "write the three flags you would add to the list"
        }
       ]
      },
      {
       "n": "21",
       "title": "The discovery toolkit",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "Research operations — recruiting participants and running a study end to end (search: UX research ops recruiting participants study logistics)",
         "search": "https://www.youtube.com/results?search_query=UX+research+ops+recruiting+participants+study+logistics",
         "video_id": null,
         "note": "list the five logistics tasks you always forget"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 21,
   "videos": 21,
   "embedded": 0,
   "files": {
    "book": "../build/fde-325/FDE-325-book.pdf",
    "labs": "../build/fde-325/FDE-325-labs.pdf",
    "exams": "../build/fde-325/FDE-325-exams.pdf",
    "answers": "../build/fde-325/FDE-325-answers.pdf",
    "pack": "../build/fde-325/FDE-325-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-330",
   "slug": "ai-assisted-engineering",
   "title": "AI-Assisted Engineering",
   "short": "AI-Assisted Engineering",
   "lede": "An assistant that has read every public repository and none of yours: how to specify the work, what belongs in the window, why verification is the job, how to review a diff you did not write, how to eval a feature that calls a model, and how to ship it without losing the plot.",
   "term": 3,
   "term_name": "Product and platform",
   "weeks": "58–62",
   "credits": 2,
   "pages": 70,
   "labs": 3,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "Working with the model",
     "blurb": "What it knows, what you must tell it.",
     "chapters": [
      {
       "n": "01",
       "title": "The pair that doesn't know your system",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Andrej Karpathy — Intro to Large Language Models",
         "search": "https://www.youtube.com/results?search_query=andrej+karpathy+intro+to+large+language+models",
         "video_id": null,
         "note": "60 min; what the model actually is, and why confidence is not knowledge"
        },
        {
         "title": "freeCodeCamp — Prompt Engineering for Developers",
         "search": "https://www.youtube.com/results?search_query=freecodecamp+prompt+engineering+for+developers",
         "video_id": null,
         "note": "90 min; the mechanics you will use daily"
        }
       ]
      },
      {
       "n": "02",
       "title": "Specifying the task",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "ArjanCodes — How to write better prompts for code",
         "search": "https://www.youtube.com/results?search_query=arjancodes+prompt+engineering+for+code",
         "video_id": null,
         "note": "20 min; interface-first requests in practice"
        },
        {
         "title": "OpenAI — Prompt engineering guide walkthrough",
         "search": "https://www.youtube.com/results?search_query=openai+prompt+engineering+guide+walkthrough",
         "video_id": null,
         "note": "25 min; structure, examples, and delimiters"
        }
       ]
      },
      {
       "n": "03",
       "title": "Context engineering",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Anthropic — Context engineering for agents",
         "search": "https://www.youtube.com/results?search_query=anthropic+context+engineering+for+agents",
         "video_id": null,
         "note": "30 min; why the window is a budget"
        },
        {
         "title": "Hamel Husain — How to build a code RAG that works",
         "search": "https://www.youtube.com/results?search_query=hamel+husain+code+rag",
         "video_id": null,
         "note": "40 min; retrieval over code, and its limits"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "Trust",
     "blurb": "Verification, review, and the evidence ladder.",
     "chapters": [
      {
       "n": "04",
       "title": "Verification is the job",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "ArjanCodes — Testing code written by an AI",
         "search": "https://www.youtube.com/results?search_query=arjancodes+testing+ai+generated+code",
         "video_id": null,
         "note": "25 min; the practical loop"
        },
        {
         "title": "mCoding — Property-based testing with Hypothesis",
         "search": "https://www.youtube.com/results?search_query=mcoding+hypothesis+property+based+testing",
         "video_id": null,
         "note": "20 min; invariants over examples"
        }
       ]
      },
      {
       "n": "05",
       "title": "Reviewing generated code",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Fireship — Code review in 100 seconds",
         "search": "https://www.youtube.com/results?search_query=fireship+code+review+100+seconds",
         "video_id": null,
         "note": "2 min; the vocabulary"
        },
        {
         "title": "GitHub — Reviewing pull requests",
         "search": "https://www.youtube.com/results?search_query=github+reviewing+pull+requests+tutorial",
         "video_id": null,
         "note": "15 min; the mechanics you will use daily"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "Systems",
     "blurb": "Evals, security, licensing.",
     "chapters": [
      {
       "n": "06",
       "title": "Evals for AI features",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "Hamel Husain — Your AI product needs evals",
         "search": "https://www.youtube.com/results?search_query=hamel+husain+your+ai+product+needs+evals",
         "video_id": null,
         "note": "45 min; the canonical talk"
        },
        {
         "title": "OpenAI — Evaluating AI systems",
         "search": "https://www.youtube.com/results?search_query=openai+evaluating+ai+systems+evals",
         "video_id": null,
         "note": "30 min; practical harness design"
        }
       ]
      },
      {
       "n": "07",
       "title": "Security and licensing",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Simon Willison — Prompt injection explained",
         "search": "https://www.youtube.com/results?search_query=simon+willison+prompt+injection+explained",
         "video_id": null,
         "note": "30 min; the original framing"
        },
        {
         "title": "LiveOverflow — Supply chain attacks explained",
         "search": "https://www.youtube.com/results?search_query=liveoverflow+supply+chain+attack+explained",
         "video_id": null,
         "note": "20 min; why a package name is an attack surface"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Practice and people",
     "blurb": "Teams, agents, and your own competence.",
     "chapters": [
      {
       "n": "08",
       "title": "Working in a team",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Gergely Orosz — AI and software engineering careers",
         "search": "https://www.youtube.com/results?search_query=gergely+orosz+ai+software+engineering+careers",
         "video_id": null,
         "note": "40 min; the labour-market view"
        },
        {
         "title": "LeadDev — Code review at scale",
         "search": "https://www.youtube.com/results?search_query=leaddev+code+review+at+scale",
         "video_id": null,
         "note": "30 min; review as the bottleneck"
        }
       ]
      },
      {
       "n": "09",
       "title": "Agents, tools and loops",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Anthropic — Building effective agents",
         "search": "https://www.youtube.com/results?search_query=anthropic+building+effective+agents",
         "video_id": null,
         "note": "30 min; workflows versus agents"
        },
        {
         "title": "LangChain — Agent loops explained",
         "search": "https://www.youtube.com/results?search_query=langchain+agent+loop+explained",
         "video_id": null,
         "note": "25 min; tools, observation, iteration"
        }
       ]
      },
      {
       "n": "10",
       "title": "Measuring yourself",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "Ali Abdaal — How to learn anything faster",
         "search": "https://www.youtube.com/results?search_query=ali+abdaal+how+to+learn+anything+faster",
         "video_id": null,
         "note": "20 min; retrieval practice and spacing, the evidence"
        },
        {
         "title": "The Coding Train — Learning to code in the age of AI",
         "search": "https://www.youtube.com/results?search_query=the+coding+train+learning+to+code+with+ai",
         "video_id": null,
         "note": "25 min; keeping the craft"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Real systems, real words",
     "blurb": "Debugging, legacy code, documents, and prompts you keep.",
     "chapters": [
      {
       "n": "11",
       "title": "Debugging with a model",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "mCoding — Debugging Python with pdb",
         "search": "https://www.youtube.com/results?search_query=mcoding+python+debugger+pdb",
         "video_id": null,
         "note": "25 min; the tool that beats guessing"
        },
        {
         "title": "Julia Evans — How to debug anything",
         "search": "https://www.youtube.com/results?search_query=julia+evans+how+to+debug",
         "video_id": null,
         "note": "30 min; a systematic method"
        }
       ]
      },
      {
       "n": "12",
       "title": "Legacy code and characterisation tests",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "Michael Feathers — Working effectively with legacy code",
         "search": "https://www.youtube.com/results?search_query=michael+feathers+working+effectively+with+legacy+code",
         "video_id": null,
         "note": "60 min; the source of the technique"
        },
        {
         "title": "GOTO Conference — Strangler Fig pattern",
         "search": "https://www.youtube.com/results?search_query=strangler+fig+pattern+martin+fowler",
         "video_id": null,
         "note": "20 min; incremental replacement"
        }
       ]
      },
      {
       "n": "13",
       "title": "Writing with a model",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "Google — Technical writing for engineers",
         "search": "https://www.youtube.com/results?search_query=google+technical+writing+for+engineers",
         "video_id": null,
         "note": "45 min; structure and audience"
        },
        {
         "title": "Ady Stokes — Writing a good README",
         "search": "https://www.youtube.com/results?search_query=how+to+write+a+good+readme+developer",
         "video_id": null,
         "note": "15 min; the checklist"
        }
       ]
      },
      {
       "n": "14",
       "title": "A prompt library",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "DAIR.AI — Prompt engineering for developers",
         "search": "https://www.youtube.com/results?search_query=dair+ai+prompt+engineering+for+developers",
         "video_id": null,
         "note": "60 min; templates and patterns"
        },
        {
         "title": "OpenAI — Prompt versioning and evaluation",
         "search": "https://www.youtube.com/results?search_query=prompt+versioning+evaluation+llm",
         "video_id": null,
         "note": "20 min; prompts as artefacts"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Six",
     "title": "Shipping",
     "blurb": "Throwaway code, and the launch review.",
     "chapters": [
      {
       "n": "15",
       "title": "Prototyping without debt",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "Google — Design sprint and prototyping",
         "search": "https://www.youtube.com/results?search_query=design+sprint+prototyping+google+ventures",
         "video_id": null,
         "note": "25 min; timeboxed learning"
        },
        {
         "title": "Fireship — Build a prototype fast",
         "search": "https://www.youtube.com/results?search_query=fireship+prototype+app+fast",
         "video_id": null,
         "note": "15 min; speed over polish"
        }
       ]
      },
      {
       "n": "16",
       "title": "Shipping an AI feature",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "OpenAI — Shipping production AI features",
         "search": "https://www.youtube.com/results?search_query=shipping+production+ai+features+llm",
         "video_id": null,
         "note": "30 min; the operational view"
        },
        {
         "title": "Chip Huyen — Designing machine learning systems",
         "search": "https://www.youtube.com/results?search_query=chip+huyen+designing+machine+learning+systems+talk",
         "video_id": null,
         "note": "45 min; drift, monitoring, and the data flywheel"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 16,
   "videos": 32,
   "embedded": 0,
   "files": {
    "book": "../build/fde-330/FDE-330-book.pdf",
    "labs": "../build/fde-330/FDE-330-labs.pdf",
    "exams": "../build/fde-330/FDE-330-exams.pdf",
    "answers": "../build/fde-330/FDE-330-answers.pdf",
    "pack": "../build/fde-330/FDE-330-pack.pdf"
   },
   "built": true
  },
  {
   "code": "FDE-400",
   "slug": "linux-networking-cloud",
   "title": "Linux, Networking & Cloud",
   "short": "Linux, Networking & Cloud",
   "lede": "A server you do not own, reached through a keyboard that is not attached to it. How to map a Linux host, prove where a failure is on the wire, read a cloud account as a set of policies and routes, run it with backups and alerts, and diagnose it at 03:00.",
   "term": 4,
   "term_name": "Infrastructure",
   "weeks": "63–68",
   "credits": 3,
   "pages": 110,
   "labs": 7,
   "kind": "core",
   "parts": [
    {
     "kicker": "Part One",
     "title": "The machine",
     "blurb": "A Linux host, mapped with evidence.",
     "chapters": [
      {
       "n": "01",
       "title": "The machine you don't own",
       "kicker": "Chapter 1",
       "videos": [
        {
         "title": "Linux File System Explained",
         "search": "https://www.youtube.com/results?search_query=linux+file+system+explained",
         "video_id": null,
         "note": "30 min; the layout you will meet on every server"
        },
        {
         "title": "What is a Forward Deployed Engineer",
         "search": "https://www.youtube.com/results?search_query=what+is+a+forward+deployed+engineer",
         "video_id": null,
         "note": "20 min; the role, in other people's words"
        }
       ]
      },
      {
       "n": "02",
       "title": "The shell as a language",
       "kicker": "Chapter 2",
       "videos": [
        {
         "title": "Bash Scripting Full Course",
         "search": "https://www.youtube.com/results?search_query=bash+scripting+full+course",
         "video_id": null,
         "note": "3 h; variables, loops, conditionals, functions"
        },
        {
         "title": "Linux Command Line for Beginners",
         "search": "https://www.youtube.com/results?search_query=linux+command+line+for+beginners",
         "video_id": null,
         "note": "60 min; the core utilities, demonstrated"
        }
       ]
      },
      {
       "n": "03",
       "title": "Files, links and where things live",
       "kicker": "Chapter 3",
       "videos": [
        {
         "title": "Linux Directory Structure Explained",
         "search": "https://www.youtube.com/results?search_query=linux+directory+structure+explained",
         "video_id": null,
         "note": "20 min; the filesystem hierarchy, path by path"
        },
        {
         "title": "Hard Links and Soft Links",
         "search": "https://www.youtube.com/results?search_query=hard+links+and+soft+links+linux",
         "video_id": null,
         "note": "15 min; demonstrations of both, including dangling links"
        }
       ]
      },
      {
       "n": "04",
       "title": "Users, groups and permissions",
       "kicker": "Chapter 4",
       "videos": [
        {
         "title": "Linux File Permissions Explained",
         "search": "https://www.youtube.com/results?search_query=linux+file+permissions+explained",
         "video_id": null,
         "note": "25 min; the bits, umask, chmod and chown"
        },
        {
         "title": "sudo and sudoers Explained",
         "search": "https://www.youtube.com/results?search_query=sudo+sudoers+explained+linux",
         "video_id": null,
         "note": "20 min; how privilege escalation is configured"
        }
       ]
      },
      {
       "n": "05",
       "title": "Processes and signals",
       "kicker": "Chapter 5",
       "videos": [
        {
         "title": "Linux Processes and Signals Explained",
         "search": "https://www.youtube.com/results?search_query=linux+processes+and+signals+explained",
         "video_id": null,
         "note": "30 min; ps, kill, states, zombies"
        },
        {
         "title": "Linux Out of Memory Killer",
         "search": "https://www.youtube.com/results?search_query=linux+oom+killer+explained",
         "video_id": null,
         "note": "15 min; why the kernel kills your app"
        }
       ]
      },
      {
       "n": "06",
       "title": "Services: systemd and what it actually does",
       "kicker": "Chapter 6",
       "videos": [
        {
         "title": "systemd Tutorial for Beginners",
         "search": "https://www.youtube.com/results?search_query=systemd+tutorial+for+beginners",
         "video_id": null,
         "note": "45 min; units, services, targets"
        },
        {
         "title": "journalctl Explained",
         "search": "https://www.youtube.com/results?search_query=journalctl+explained+linux",
         "video_id": null,
         "note": "20 min; filtering logs by unit and time"
        }
       ]
      },
      {
       "n": "07",
       "title": "Logs you can actually read",
       "kicker": "Chapter 7",
       "videos": [
        {
         "title": "Linux Log Files and journalctl",
         "search": "https://www.youtube.com/results?search_query=linux+log+files+journalctl+explained",
         "video_id": null,
         "note": "30 min; where logs go and how to query them"
        },
        {
         "title": "Structured Logging in Python",
         "search": "https://www.youtube.com/results?search_query=structured+logging+python+json",
         "video_id": null,
         "note": "20 min; fields instead of sentences"
        }
       ]
      },
      {
       "n": "08",
       "title": "Disk, CPU and pressure",
       "kicker": "Chapter 8",
       "videos": [
        {
         "title": "Linux Performance Tools (Brendan Gregg)",
         "search": "https://www.youtube.com/results?search_query=brendan+gregg+linux+performance+tools",
         "video_id": null,
         "note": "60 min; the map of tools and what each answers"
        },
        {
         "title": "vmstat and iostat Explained",
         "search": "https://www.youtube.com/results?search_query=vmstat+iostat+explained+linux",
         "video_id": null,
         "note": "25 min; reading the numbers"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Two",
     "title": "The wire",
     "blurb": "From an address to a packet capture.",
     "chapters": [
      {
       "n": "09",
       "title": "Addresses, subnets and routes",
       "kicker": "Chapter 9",
       "videos": [
        {
         "title": "Subnetting Made Easy",
         "search": "https://www.youtube.com/results?search_query=subnetting+made+easy",
         "video_id": null,
         "note": "40 min; CIDR, masks, and how to divide a range"
        },
        {
         "title": "Linux ip command tutorial",
         "search": "https://www.youtube.com/results?search_query=linux+ip+command+tutorial+iproute2",
         "video_id": null,
         "note": "25 min; ip addr, ip route, ip neigh"
        }
       ]
      },
      {
       "n": "10",
       "title": "DNS in practice",
       "kicker": "Chapter 10",
       "videos": [
        {
         "title": "DNS Explained",
         "search": "https://www.youtube.com/results?search_query=dns+explained+how+it+works",
         "video_id": null,
         "note": "25 min; the resolution path, visually"
        },
        {
         "title": "dig command tutorial",
         "search": "https://www.youtube.com/results?search_query=dig+command+tutorial",
         "video_id": null,
         "note": "20 min; every query you will need"
        }
       ]
      },
      {
       "n": "11",
       "title": "TCP, TLS and the handshake",
       "kicker": "Chapter 11",
       "videos": [
        {
         "title": "TCP/IP Illustrated — the handshake, explained",
         "search": "https://www.youtube.com/results?search_query=tcp+three+way+handshake+explained",
         "video_id": null,
         "note": "20 min; SYN, SYN-ACK, ACK with packet captures"
        },
        {
         "title": "TLS Handshake Explained",
         "search": "https://www.youtube.com/results?search_query=tls+handshake+explained",
         "video_id": null,
         "note": "20 min; TLS 1.2 versus 1.3"
        },
        {
         "title": "curl and openssl s_client tutorial",
         "search": "https://www.youtube.com/results?search_query=curl+openssl+s_client+tutorial",
         "video_id": null,
         "note": "25 min; diagnosing TLS from the command line"
        }
       ]
      },
      {
       "n": "12",
       "title": "HTTP over the wire",
       "kicker": "Chapter 12",
       "videos": [
        {
         "title": "HTTP Headers Explained",
         "search": "https://www.youtube.com/results?search_query=http+headers+explained",
         "video_id": null,
         "note": "25 min; requests, responses, and the important fields"
        },
        {
         "title": "Reverse Proxy vs Load Balancer",
         "search": "https://www.youtube.com/results?search_query=reverse+proxy+vs+load+balancer+explained",
         "video_id": null,
         "note": "20 min; what sits in front and why"
        }
       ]
      },
      {
       "n": "13",
       "title": "Firewalls, NAT and proxies",
       "kicker": "Chapter 13",
       "videos": [
        {
         "title": "iptables and firewalld Explained",
         "search": "https://www.youtube.com/results?search_query=iptables+firewalld+explained",
         "video_id": null,
         "note": "30 min; chains, policies, and how to read rules"
        },
        {
         "title": "NAT Explained",
         "search": "https://www.youtube.com/results?search_query=nat+explained+network+address+translation",
         "video_id": null,
         "note": "20 min; what rewriting does to a connection"
        }
       ]
      },
      {
       "n": "14",
       "title": "Reading packets",
       "kicker": "Chapter 14",
       "videos": [
        {
         "title": "tcpdump tutorial",
         "search": "https://www.youtube.com/results?search_query=tcpdump+tutorial+filters",
         "video_id": null,
         "note": "30 min; capture and filter syntax"
        },
        {
         "title": "Wireshark Tutorial for Beginners",
         "search": "https://www.youtube.com/results?search_query=wireshark+tutorial+for+beginners",
         "video_id": null,
         "note": "40 min; reading a stream, finding retransmissions"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Three",
     "title": "The platform",
     "blurb": "Accounts, compute, storage, networks and cost.",
     "chapters": [
      {
       "n": "15",
       "title": "Cloud accounts and identity",
       "kicker": "Chapter 15",
       "videos": [
        {
         "title": "AWS IAM Explained",
         "search": "https://www.youtube.com/results?search_query=aws+iam+explained+roles+policies",
         "video_id": null,
         "note": "35 min; users, roles, policies, trust"
        },
        {
         "title": "Cloud Identity and Least Privilege",
         "search": "https://www.youtube.com/results?search_query=least+privilege+cloud+iam",
         "video_id": null,
         "note": "25 min; how permissions are narrowed in practice"
        }
       ]
      },
      {
       "n": "16",
       "title": "Compute choices",
       "kicker": "Chapter 16",
       "videos": [
        {
         "title": "Virtual Machines vs Containers vs Serverless",
         "search": "https://www.youtube.com/results?search_query=virtual+machines+vs+containers+vs+serverless",
         "video_id": null,
         "note": "30 min; the trade-offs, clearly"
        },
        {
         "title": "AWS Compute Services Overview",
         "search": "https://www.youtube.com/results?search_query=aws+compute+services+overview+ec2+lambda+ecs",
         "video_id": null,
         "note": "30 min; what each service is for"
        }
       ]
      },
      {
       "n": "17",
       "title": "Object storage",
       "kicker": "Chapter 17",
       "videos": [
        {
         "title": "Object Storage Explained",
         "search": "https://www.youtube.com/results?search_query=object+storage+explained+s3",
         "video_id": null,
         "note": "25 min; the model, and how it differs from a filesystem"
        },
        {
         "title": "AWS S3 Tutorial",
         "search": "https://www.youtube.com/results?search_query=aws+s3+tutorial+cli",
         "video_id": null,
         "note": "45 min; buckets, policies, versioning, CLI"
        }
       ]
      },
      {
       "n": "18",
       "title": "The virtual network",
       "kicker": "Chapter 18",
       "videos": [
        {
         "title": "AWS VPC Explained",
         "search": "https://www.youtube.com/results?search_query=aws+vpc+explained+subnets+route+tables",
         "video_id": null,
         "note": "40 min; the pieces and how they connect"
        },
        {
         "title": "VPC Peering and Transit Gateway",
         "search": "https://www.youtube.com/results?search_query=vpc+peering+transit+gateway+explained",
         "video_id": null,
         "note": "30 min; connecting networks"
        }
       ]
      },
      {
       "n": "19",
       "title": "Managed services and their edges",
       "kicker": "Chapter 19",
       "videos": [
        {
         "title": "Managed Databases Explained",
         "search": "https://www.youtube.com/results?search_query=managed+database+rds+explained",
         "video_id": null,
         "note": "30 min; what the provider runs for you"
        },
        {
         "title": "Message Queues Explained",
         "search": "https://www.youtube.com/results?search_query=message+queue+explained+sqs",
         "video_id": null,
         "note": "25 min; at-least-once, visibility, dead letters"
        }
       ]
      },
      {
       "n": "20",
       "title": "What it costs",
       "kicker": "Chapter 20",
       "videos": [
        {
         "title": "AWS Cost Explorer Tutorial",
         "search": "https://www.youtube.com/results?search_query=aws+cost+explorer+tutorial",
         "video_id": null,
         "note": "25 min; grouping, filtering, forecasting"
        },
        {
         "title": "Cloud Cost Optimisation Explained",
         "search": "https://www.youtube.com/results?search_query=cloud+cost+optimization+explained",
         "video_id": null,
         "note": "30 min; where the money actually goes"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Four",
     "title": "Running it",
     "blurb": "Configuration, backups, alerts, runbooks.",
     "chapters": [
      {
       "n": "21",
       "title": "Configuration and secrets",
       "kicker": "Chapter 21",
       "videos": [
        {
         "title": "The Twelve-Factor App Explained",
         "search": "https://www.youtube.com/results?search_query=twelve+factor+app+explained",
         "video_id": null,
         "note": "25 min; config, secrets, and deployment"
        },
        {
         "title": "Secrets Management Explained",
         "search": "https://www.youtube.com/results?search_query=secrets+management+explained+vault",
         "video_id": null,
         "note": "30 min; stores, rotation, injection"
        }
       ]
      },
      {
       "n": "22",
       "title": "Backups that restore",
       "kicker": "Chapter 22",
       "videos": [
        {
         "title": "Backup and Disaster Recovery Explained",
         "search": "https://www.youtube.com/results?search_query=backup+disaster+recovery+rpo+rto+explained",
         "video_id": null,
         "note": "25 min; RPO, RTO, and what they cost"
        },
        {
         "title": "PostgreSQL Backup and Restore",
         "search": "https://www.youtube.com/results?search_query=postgresql+pg_dump+pg_restore+tutorial",
         "video_id": null,
         "note": "35 min; logical dumps, done properly"
        }
       ]
      },
      {
       "n": "23",
       "title": "The things you watch",
       "kicker": "Chapter 23",
       "videos": [
        {
         "title": "Prometheus and Grafana Tutorial",
         "search": "https://www.youtube.com/results?search_query=prometheus+grafana+tutorial+beginners",
         "video_id": null,
         "note": "60 min; metrics, queries, dashboards"
        },
        {
         "title": "The Four Golden Signals",
         "search": "https://www.youtube.com/results?search_query=four+golden+signals+sre",
         "video_id": null,
         "note": "20 min; why these four and not forty"
        }
       ]
      },
      {
       "n": "24",
       "title": "Runbooks, alerts and the 03:00 test",
       "kicker": "Chapter 24",
       "videos": [
        {
         "title": "Runbooks and Incident Response",
         "search": "https://www.youtube.com/results?search_query=runbook+incident+response+sre",
         "video_id": null,
         "note": "25 min; what a runbook contains and how to keep it true"
        },
        {
         "title": "Blameless Postmortems",
         "search": "https://www.youtube.com/results?search_query=blameless+postmortem+explained",
         "video_id": null,
         "note": "20 min; the format and the culture"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Five",
     "title": "Diagnosis",
     "blurb": "A method, and five worked outages.",
     "chapters": [
      {
       "n": "25",
       "title": "Diagnosing by narrowing",
       "kicker": "Chapter 25",
       "videos": [
        {
         "title": "How to Debug Anything",
         "search": "https://www.youtube.com/results?search_query=how+to+debug+systematically+engineering",
         "video_id": null,
         "note": "30 min; hypotheses, bisection, evidence"
        },
        {
         "title": "Incident Response Walkthrough",
         "search": "https://www.youtube.com/results?search_query=incident+response+walkthrough+sre",
         "video_id": null,
         "note": "40 min; a real incident, narrated"
        }
       ]
      },
      {
       "n": "26",
       "title": "Five classic outages, worked",
       "kicker": "Chapter 26",
       "videos": [
        {
         "title": "Postmortem of a Real Outage",
         "search": "https://www.youtube.com/results?search_query=postmortem+outage+analysis+engineering",
         "video_id": null,
         "note": "40 min; a public incident taken apart"
        },
        {
         "title": "Debugging Production Systems",
         "search": "https://www.youtube.com/results?search_query=debugging+production+systems+talk",
         "video_id": null,
         "note": "45 min; a practitioner working live"
        }
       ]
      }
     ]
    },
    {
     "kicker": "Part Six",
     "title": "The engagement",
     "blurb": "A customer's cloud, and the handover.",
     "chapters": [
      {
       "n": "27",
       "title": "Working inside a client's cloud",
       "kicker": "Chapter 27",
       "videos": [
        {
         "title": "Working with Client Stakeholders",
         "search": "https://www.youtube.com/results?search_query=technical+consultant+working+with+client+stakeholders",
         "video_id": null,
         "note": "30 min; communication in a delivery role"
        },
        {
         "title": "Change Management for Engineers",
         "search": "https://www.youtube.com/results?search_query=change+management+for+engineers",
         "video_id": null,
         "note": "25 min; approvals without losing speed"
        }
       ]
      },
      {
       "n": "28",
       "title": "Handover and the review",
       "kicker": "Chapter 28",
       "videos": [
        {
         "title": "How to Hand Over a Project",
         "search": "https://www.youtube.com/results?search_query=project+handover+technical+documentation",
         "video_id": null,
         "note": "20 min; what a recipient actually needs"
        },
        {
         "title": "Infrastructure as Code Overview",
         "search": "https://www.youtube.com/results?search_query=infrastructure+as+code+overview",
         "video_id": null,
         "note": "30 min; the next course, previewed"
        }
       ]
      }
     ]
    }
   ],
   "chapters": 28,
   "videos": 57,
   "embedded": 0,
   "files": {
    "book": "../build/fde-400/FDE-400-book.pdf",
    "labs": "../build/fde-400/FDE-400-labs.pdf",
    "exams": "../build/fde-400/FDE-400-exams.pdf",
    "answers": "../build/fde-400/FDE-400-answers.pdf",
    "pack": "../build/fde-400/FDE-400-pack.pdf"
   },
   "built": true
  }
 ]
};
