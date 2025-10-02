from app.message_interfaces.feedback_modal import feedback_modal
from app.workers import get_output_channel



#decorate this function with @app.command('/name-of-command') where app is a slack bolt

def collect_feedback(ack, client, body, event, message, logger):
    logger.info(json.dumps(message, indent=4))
    ack()
    # global channel
    global res_url
    res_url = body['response_url']
    channel = body['channel_id']
    logger.info(
        f'\nchannel {channel}\nresponse url: {res_url}')

    try:
        
        result = client.views_open(
            trigger_id=body["trigger_id"],
            view=feedback_modal(events)
        )
        logger.info(result)

    except Exception as e:
        logger.error(f"Error publishing form modal: {e}")

#decorate this function with @app.view('/name-of-modal-callback') where app is a slack bolt
# The modal callback name is defined in the modal itself
def save_feedback(ack, say, body, logger, client):

    ack()
    output_channel = get_output_channel(client, 'testing-bots')
    logger.info(f'have output channel id of {output_channel}')

    logger.info(json.dumps(body, indent=4))
    responses = body['view']['state']['values']
    logger.info(f'title {responses["title"]}')
    logger.info(f'description {responses["description"]}')
    logger.info(
        f"customers {responses['customers']['customer-select-action']['selected_options']}")
    # global channel
    global thread_ts
    global res_url
    logger.info(
        f'\nchannel {channel}\nresponse url: {res_url}')


    # 1 parse inputs to standard form

    # 2 push comment inputs into database

    # 3 push comment inputs into google sheet
    #TODO: eventually this tast will need to be abstracted to an orchestration api

    # 4 post to output channel

    # 5 post to private message with reporting user



    # # handle multi select vs single select:
    # cust_str = ''
    # # value = 0
    # if len(responses['customers']['customer-select-action']['selected_options']) > 1:
    #     cust_str = ', '.join([x['text']['text'] for x in responses['customers']
    #                         ['customer-select-action']['selected_options']])
        
    # else:
    #     cust_str = responses['customers']['customer-select-action']['selected_options'][0]['text']['text']
    #     value = list(filter(lambda x: x['id'] == int(responses['customers']['customer-select-action']
    #                  ['selected_options'][0]['value']), get_current_event()))[0]['company']['opportunity_value']
    # value =  sum([x['company']['opportunity_value'] for x in get_current_event(
    #     ) if x['id'] in [int(y['value']) for y in responses['customers']['customer-select-action']['selected_options']]])
    # logger.info(f'value {value}')
    # say_res = say(text=f"<@{body['user']['id']}> has submitted a form", blocks=modal_response(customers=cust_str,
    #                                                                                           title=responses['title']['title_input']['value'], body=responses['description']['description_input']['value']), channel=output_channel)
    # add_comment_to_db(
    #     body['user']['id'], responses['description']['description_input']['value'], value)

    # link = append_comment_to_sheet(os.environ.get('GOOGLE_SHEET_ID'), 'sheet1', [
    #     responses['title']['title_input']['value'], responses['description']['description_input']['value'], cust_str, value, timestamp()])

    # logger.info(link)

    # say(text=f"<@{body['user']['id']}> has submitted a form, follow up here: {link}",
    #     # blocks=modal_response(customer=responses['customers']['customer_input']['value'],
    #     #     title=responses['title']['title_input']['value'], body=responses['description']['description_input']['value']),
    #     channel=body['user']['id'])