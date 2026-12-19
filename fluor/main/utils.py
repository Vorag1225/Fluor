def navpan(request):
    panel = [
        {'title': 'Fluor',
         'url_name': 'main',
         'url_path': None,
         'url_query': None,
        },
        {'title': 'Communities',
         'url_name': 'communities',
         'url_path': None,
         'url_query': None,
        },
    ]
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            panel.append({
                'title': "Admin panel",
                'url_name': 'admin:index',
                'url_path': None,
                'url_query': None,
             })
        panel.append({
            'title': 'Create post',
            'url_name': 'create_post',
            'url_path': None,
            'url_query': None,
        })
        panel.append({
            'title': 'Profile',
            'url_name': 'profile',
            'url_path': request.user.id,
            'url_query': None,
        })
        panel.append({
            'title': 'Log out',
            'url_name': 'logout',
            'url_path': None,
            'url_query': f'next={request.path}',
        })
    else:
        panel.append({
            'title': "Log in",
            'url_name': 'login',
            'url_path': None,
            'url_query': f'next={request.path}',
        })
        panel.append({
            'title': "Sign up",
            'url_name': 'registration',
            'url_path': None,
            'url_query': f'next={request.path}'
        })
    return panel

