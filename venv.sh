switch "$argv[1]"
    case enter
        . "$(dirname "$(status filename)")/.venv/bin/activate.fish"
    case exit
        deactivate
    case '*'
        echo "Usage: source venv.sh enter|exit"
        echo "  source venv.sh enter  — activate the venv"
        echo "  source venv.sh exit   — deactivate the venv"
end
