#!/bin/bash

run()
{
    rm log.txt || true
    python3 pet_watcher.py > log.txt 2>&1 &
    tail -f log.txt
}

lint()
{
    pylint pet_watcher.py send_email.py detect_motion.py logger.py motion_options.py get_commands.py
}

stop()
{
    if pkill -TERM -f '^python3 pet_watcher\.py$'; then
        echo "Stopped pet_watcher.py"
    else
        echo "No python3 pet_watcher.py process found"
    fi
}

Help()
{
    echo "Run one or more bash snippets. Enter one or more of the following commands:"
    echo
    echo "  run    # runs the watcher"
    echo "  lint   # does lint"
    echo "  stop   # stops the watcher"
    echo
}

# Check if no arguments are passed
if [ $# -eq 0 ]; then
    Help
    exit 0
fi

while (( "$#")); do
    case $1 in
        lint)
            lint;;
        run)
            run;;
        stop)
            stop;;
        *)
            Help;;
    esac
    shift
done
